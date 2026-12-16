# 奇械志动作库

把武侠表演按节拍拆开，选一段看身法，也可以整组带走。库内有 **15 组连排、75 个分段、178 份 BVH**，覆盖单人、双人和四人动画。离线预览可以转动视角、逐帧查看和单独观察某个角色。

![孤鹤穿云，青衣腾越，朱衣低身穿过，二人落地回望](preview.gif)

*第 14 组《孤鹤穿云》 · 5 秒人偶联排*　[正面原速](assets/motions/14_孤鹤穿云/孤鹤穿云_正面连排.mp4) · [双视角](assets/motions/14_孤鹤穿云/孤鹤穿云_动作预览.mp4) · [三维人偶与机位](assets/motions/14_孤鹤穿云/孤鹤穿云_联排.glb)

## 在 Codex 里使用

[下载技能包](https://github.com/fatiaowu-desktop/fatiao-wuxia-motion/releases/latest/download/fatiao-wuxia-motion.zip)，把解压后的 `fatiao-wuxia-motion` 文件夹放进 `~/.codex/skills/`。如果设置了 `CODEX_HOME`，使用其下的 `skills/`。确认 `SKILL.md` 位于技能文件夹第一层，重新打开 Codex 后在新会话中输入以下任一句。

> 用 $fatiao-wuxia-motion 找一段两人一高一低交换位置的轻功，先给我看原速预览。

> 用 $fatiao-wuxia-motion 导出《抬眼逐影》里的「落步接彩」。四个人分轨，保留原来的站位，附一份节拍表。

## 直接查看和提取

在本地打开 [assets/motions/动作库.html](assets/motions/动作库.html)。保留同级文件及子目录。选「合」看整组，空格播放，左右键逐帧，拖动人偶切换视角。只有跳转到电影参考链接才需要联网。

也可以从仓库根目录运行以下命令。使用 Python 3.9 或更新版本即可。分段视频需要带 libx264 的 FFmpeg，省略 `--preview` 就只导出动作和节拍。

```sh
python3 scripts/motion.py list
python3 scripts/motion.py list --cast 2 换边
python3 scripts/motion.py list --group 14
python3 scripts/motion.py show 一鹤横江
python3 scripts/motion.py export 14-02 --out ./一鹤横江 --preview
python3 scripts/motion.py verify
```

`14-02` 对应整组的第 23 到 49 帧，含首尾共 27 帧。输出目录里有甲乙两条 BVH、一份带节拍与角色信息的 `motion.json` 和可选的 MP4。用 `14-00` 或组名可以提取整组。每次导出使用新目录。

相邻两段共用一个边界帧，预览末帧的画面标签有时已切换到下一段。按原顺序重接时，第二段及之后各省去首帧。

## 选段指南

| 想看什么 | 推荐组别 |
| --- | --- |
| 单人起落、转身与收势 | 01 柱廊起落、06 叶落归静 |
| 双人错身、失衡、追逐与迟应 | 02 错身留影、04 倾身复稳、05 檐下追风、07 风定回身 |
| 四人各自的反应时间 | 03 抬眼逐影 |
| 双人轻功、腾越、换边与落点 | 08 惊鸿折返、09 双燕穿花、10 踏水回澜、11 月满长空、12 掠水惊鸿 |
| 借位、接触与机位变化 | 13 疾雨折枝、14 孤鹤穿云、15 回雪无声 |

BVH 按 24 fps 采样，厘米制，Y 向上。多人共用起始帧和空间原点。角色身材变化后需重新适配骨骼、足底和接触点。第 09–11 组的光影独立于骨骼。第 13–15 组另附 [带两台相机的 GLB 联排](assets/motions/惊险三式_联排.glb) 和 [机位说明](assets/motions/惊险三式_对决排演.md)。

[技能说明](SKILL.md) · [原速合片](assets/motions/惊险三式_正面连排.mp4) · [借位和接触对照](assets/motions/惊险三式_借位与接触.mp4) · [节奏研究手记](assets/motions/电影动作戏选段.md)

动作和人偶预演均为原创编排。参考电影仅保留观察记录、时间码与外部链接。包内不含电影画面、音轨、演员模型或从影片提取的动捕。
