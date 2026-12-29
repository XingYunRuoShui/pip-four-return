# 弹芯 04　Pip04

一件 10 秒单镜产品广告。镜头从摇杆帽的防滑纹拉开。两支摇杆露出球套、金属轴与轴承座，四颗按键带起触点，弹簧跟着伸长。机件落座，指示灯依次亮起，方向键和摇杆再次响应。

[直接播放成片](07_output/Pip04.mp4)　·　[低码率小样](08_preview/preview.mp4)　·　[分解和装回](08_preview/compare-052-119-179.jpg)

## 怎么检查

1. 用 Blender 5.2.4 LTS 打开 [Pip04.blend](01_project/Pip04.blend)。按数字小键盘 0 切到相机，按空格观看关键帧。第 119 帧打开时正是分离状态。镜头位置和 Look here 对焦对象都有动画。
2. 跳到第 52 帧查看装配状态。第 119 帧左帽上升约 32.93 mm，右侧四个按键下能看到各自的触点、导向与钢簧。第 179 帧完成装回。第 187 至 212 帧可逐帧看按压回弹。三帧变换差见 [CSV](08_preview/回位实测.csv)。偏差以控制器为准，供检查动画落点。
3. 展开集合 04 Gimbals，在第 119 帧选择 Left · Lift 03 / thumb pad，按 G、Z 试移。滚花和帽面应该一起移动，金属轴留在原处。按 Esc 取消。05 Switches 中各 Steel return spring 曲线的形态键 Released 表示装配导向行程，Elastic response 是阻尼运动的实际烘焙偏差。
4. 查看 [首中尾](08_preview/ends-001-120-240.jpg) 和 [同帧核对](08_preview/same-frame-119.jpg)。同帧图左侧为第 119 帧原渲染，右侧是视频同帧。成片 1920 × 1080，24 fps，240 帧。导出的 16 位 PNG 按序放在 04_render/shot01，每帧与工程帧号相同。
5. F12 可重新渲染当前帧。Cycles 36 采样，AgX，OptiX 降噪。无 NVIDIA 显卡时可改 CPU 和 OpenImageDenoise，无需安装插件。四颗键下的触点和弹簧已烘焙进工程，另附 [复算说明](03_cache/README.md) 和 [960 行采样](03_cache/contacts.csv)。工程无需加载外置缓存或贴图。声音在 05_edit 的封装步骤合入。主工程无需运行任何附带脚本。确认烘焙时可在第 90 和 93 帧对照二号键的弹簧响应，偏差值分别约为 +1.425 和 −0.735 mm。
6. 本件按成片 10 秒 × 25 元/秒计，合计 250 元。以平台确认的美元订单结算，平台费用按订单规则计算。交客户实际审阅，以客户答复为验收依据。

[工程清单](manifest.json)　·　[分镜表](shotlist.csv)　·　[来源与授权说明](RIGHTS.md)　·　[文件范围](DELIVERY.md)

## 版本与离线验证

制作和复开均为 Blender **5.2.4 LTS**，2026 年 11 月 10 日构建。可查 [Blender Foundation 5.2 LTS 版本列表](https://www.blender.org/releases/5-2/) 中的 5.2.4 和 [官方版本归档](https://download.blender.org/release/Blender5.2/)。[本工程读取记录](08_preview/build.json) 里的 project_file_version 是文件内部格式编号，应用版本看 application。

[03_cache/offline.py](03_cache/offline.py) 可以不启动 Blender 独立验证四个弹簧。解压后在本目录运行 `python 03_cache/offline.py`。只用 Python 标准库，以从工程读出的支座和键帽为输入，逐步计算并比较实际烘焙变换、形态键和采样表。关键数字、依赖及可选的重新取数方式见 [缓存说明](03_cache/README.md)。
