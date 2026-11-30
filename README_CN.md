# 先看这里

项目题目沿用你原先的提案：**改善 2D 游戏中的高速碰撞检测，用 Swept AABB 防止穿过薄墙。**

## 现在先做这几步

1. 解压整个提交包。
2. 找到 `dist/HighSpeedCollision_Windows.zip`，再把它完整解压。
3. 在第二次解压出来的文件夹中，双击 `HighSpeedCollision.exe`。
4. 按 `1` 看高速穿墙，按 `2` 看低速，按 `3` 看不碰撞，按 `4/5/6` 看反向、斜向和厚墙。
5. 打开 `docs/Project2_Report.pdf`，核对姓名 ZHENG DACHENG 和学号 2024100232。
6. 在最终报告最后加入你说的 AI 使用说明。`docs/Report_editable.html` 是可编辑版本，可以用 Word 打开后编辑并导出 PDF；`Report_source.md` 是文字源稿。编辑后仍需检查最终 PDF 是否为 4 页。
7. 确认 GitHub 公开仓库中有源码、报告、视频和可执行文件压缩包。用未登录的浏览器检查链接是否能打开。
8. 在课程提交页按要求提交真实的 GitHub URL，或上传只包含该 URL 的 TXT / HTML 文件；同时按要求附上整个 ZIP。没有生成真实仓库 URL 前，GitHub 链接这一项还没有完成。

提交时间按课程网页的 2026 年 11 月 30 日 23:59 准备。原 PDF 写的 11 月 31 日不存在。

## 你拿到的东西

| 内容 | 在哪里 |
| --- | --- |
| 完整 Python 源码 | 根目录的 `.py` 文件 |
| Windows 可执行程序与运行环境 | `dist/HighSpeedCollision_Windows.zip` |
| 四页韩文报告 | `docs/Project2_Report.pdf` |
| 可编辑报告 | `docs/Report_editable.html`、`docs/Report_source.md` |
| 36 秒运行视频 | `media/execution_demo.avi` |
| 原始实验结果 | `results/accuracy.csv`、`results/summary.json` |
| 中文原理解释与韩文演讲稿 | `EXPLAIN_CN.md` |

视频由实际运行的 Pygame 绘制帧生成，包含六个场景，无配音。它不是桌面录屏。AVI 使用 MJPEG 编码。

## 课堂要求与你的实际项目

| 老师看什么 | 项目中对应的东西 |
| --- | --- |
| 必要性 20% | 解释高速物体为什么会穿墙，以及漏检的后果 |
| 基础实现 30% | 自己实现的 AABB 静态重叠判定与离散对照 |
| 深化实现 50% | Swept AABB、TOI、法线、首次接触定位、边界处理和对比实验 |

不要把“画面做得漂亮”作为核心贡献。核心是从“只检查某一时刻”扩展到“检查整段移动”，并用相同条件证明它为什么有效、代价是什么。

## 上传 GitHub

公开仓库意味着报告和文件中的姓名、学号也会公开。你已选择公开仓库。

连接账号后可建立如 `swcon211-swept-aabb` 的公开仓库，把提交包解压后的内容上传到仓库根目录。`dist` 中的可执行文件 ZIP 必须保留完整，不要只上传 EXE。不要把整个外层提交 ZIP 当成唯一源码；老师应能直接浏览 `.py` 文件和 README。

如果通过 GitHub 网页上传：新建仓库后选择 Add file → Upload files，拖入解压后的文件及目录，确认内容后提交。若单次文件数过多，可分批提交。复制真实仓库地址到 `GitHub_Link.txt`，再加入最终提交 ZIP。不要使用占位链接。

## 最后补充的说明

你要求自行在报告末尾说明借助 AI。可据实际情况写：

> 제작 과정에서 생성형 AI를 코드 및 문서 작성과 디버깅에 활용했습니다.

意思是：制作过程中使用生成式 AI 协助代码和文档编写及调试。不要加入没有实际发生的“全部独立编写”或“已经完全理解”等声明。
