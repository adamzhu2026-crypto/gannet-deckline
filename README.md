# 脚下的绳圈 · GANNET

WindpostCanvas 为 BA-024/270 制作的单件动画试作。三名船员在风浪里向甲板内侧拖网。橙色缆绳绷起，中间红衣船员的右脚跟被绊住。他松手后向后跌倒，两名同伴继续稳住网。红衣船员扶着地面坐起，把脚从绳圈旁抽回再和同伴一起把网拉上来。

在 07_output/GANNET.mp4 看全片。时长 30 秒，分辨率 1280 × 720，24 帧每秒，画面叙事，无声。第 1、181、361、541 帧切换机位。每镜持续 180 帧，逐帧文件使用全片帧号。08_preview 内每个镜头有首中尾联系表、中帧原图和 7.5 秒的小样。

## 打开和修改

1. 用 Blender 4.5.18 LTS 打开 01_project/GANNET.blend。可保持禁用脚本自动执行。主场景使用米制，单位比例 1。切换到相机视图，按空格播放时间轴。材质使用 Shader to RGB 节点，查看完整明暗色块请选择 EEVEE 渲染预览。
2. 展开 01 CHAR，RIG_OTTER、RIG_TERN、RIG_SKUA 三名船员各有 15 根分层骨骼。部件按骨骼父级绑定。姿态模式改四肢、头、躯干。服装、手套和表情均能分别调整。
3. 02 PROP 的 TOP LINE 是带浮球的网纲，BRAILED NET 是带形态键的菱形网面，WARP | heel 是缠脚的橙色缆绳中段。两侧船员的四只手从开头到结尾握住网纲，中间红衣船员在第 311 帧之后松手，第 552 帧重新握住。要调整跌倒的过程，可从第 327 帧看右脚跟和缆绳的位置，到第 369 帧重心落到最低处附近。修改网纲运动时需同时调整手部和网面。
4. 03 SET 中 GANNET | deck 是船体和船上人物道具的父级，可改变横摇、纵摇与升沉。背景海面、雨线和涌浪独立于船体，在 04 SET 与 05 MOTION 中。渔网和绳缆通过形态键和物体动画改变形态。动作已落在时间轴上，回放不依赖运行时求解。
5. 07 SHOTS 有四台相机，位移、旋转和焦距均可修改。切点由时间轴标记绑定，无另行剪辑的转场。F12 渲染当前帧。选第 90、270、450、630 帧时可与相应的 match 图对照。渲染设置为 EEVEE 8 采样、Standard、RGB 16 位 PNG。默认保存路径为 //../04_render/SH01/####。若从界面批量渲染，请按 shotlist.csv 中的每段起止帧切换到对应 SHxx 目录。

## 校验及重建

在项目根目录执行。只测源工程时省去最后的 -- images。执行时读取已保存的动画与分镜，退出后不保存改动。

```
blender -b --factory-startup --disable-autoexec 01_project/GANNET.blend --python-exit-code 13 --python 01_project/verify.py -- images
```

完整包应有 13 项 PASS 和 VERIFIED GANNET。检查涵盖 3840 个握持参考点、34 帧脚跟与缆绳的相对位置、跌倒和起身时机、渔网形态键、海面与船体起伏。核对使用绑定参考点，渔网、雨丝、人物和绳索的互相遮挡还需目视检查。把 images 换成 test-short、test-format、test-cut、test-grip、test-warp、test-net、test-roll 之一，可在内存中模拟缩短时间轴、降低位深、删掉切点、移动手掌、停用橙色缆绳动作、停用网面动画和停用船体运动。检查 01、02、04、06、07、11、12 分别应当中断，进程返回 13。

要在副本按分镜重渲和重新编码，可用以下命令。重渲会覆盖原帧，重编码会覆盖成片和预览。第二步另需 Python 3 及含 libx264 的 FFmpeg 7.1。打开源文件和单帧渲染无需这两项。

```
blender -b --factory-startup --disable-autoexec 01_project/GANNET.blend --python-exit-code 13 --python 01_project/render.py -- 1 720
python 05_edit/encode.py ffmpeg
```

原包摘要见 SHA256SUMS.txt，执行记录见 CHECKS.txt。硬件、显卡驱动和软件版本不同，边缘采样等处可能略有差别。RIGHTS.md、CONTRACT-INDEX.md 与 manifest.json 分别列出创作来源及授权、附件对照和文件明细。
