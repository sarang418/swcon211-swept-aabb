"""Minimal MJPEG AVI writer for recording this program's rendered frames.

Pillow is needed only for video creation, not interactive use.
"""
import io
import struct
from pathlib import Path
from PIL import Image


def chunk(tag, data):
    return tag+struct.pack('<I',len(data))+data+(b'\0' if len(data)%2 else b'')


class AviWriter:
    def __init__(self,path,width,height,fps,source_size=None):
        self.path=Path(path); self.path.parent.mkdir(parents=True,exist_ok=True)
        self.width=width; self.height=height; self.fps=fps
        self.source_size=source_size or (width,height)
        self.frames=[]

    def __enter__(self):
        return self

    def add_rgb(self, raw):
        image=Image.frombytes('RGB',self.source_size,raw)
        if image.size != (self.width,self.height):
            image=image.resize((self.width,self.height),Image.Resampling.LANCZOS)
        buf=io.BytesIO(); image.save(buf,format='JPEG',quality=68,optimize=True)
        self.frames.append(buf.getvalue())

    def __exit__(self, *error):
        if error[0]: return
        n=len(self.frames); max_frame=max(map(len,self.frames))
        avih=struct.pack('<14I',round(1_000_000/self.fps),max_frame*self.fps,0,0x10,n,0,1,max_frame,self.width,self.height,0,0,0,0)
        strh=struct.pack('<4s4sIHHIIIIIIIIhhhh',b'vids',b'MJPG',0,0,0,0,1,self.fps,0,n,max_frame,0xffffffff,0,0,0,self.width,self.height)
        strf=struct.pack('<IiiHH4sIiiII',40,self.width,self.height,1,24,b'MJPG',self.width*self.height*3,0,0,0,0)
        hdrl=chunk(b'LIST',b'hdrl'+chunk(b'avih',avih)+chunk(b'LIST',b'strl'+chunk(b'strh',strh)+chunk(b'strf',strf)))
        index=[]; offset=4
        for f in self.frames:
            index.append(struct.pack('<4sIII',b'00dc',0x10,offset,len(f)))
            offset+=8+len(f)+(len(f)%2)
        movi=chunk(b'LIST',b'movi'+b''.join(chunk(b'00dc',f) for f in self.frames))
        payload=b'AVI '+hdrl+movi+chunk(b'idx1',b''.join(index))
        self.path.write_bytes(b'RIFF'+struct.pack('<I',len(payload))+payload)
