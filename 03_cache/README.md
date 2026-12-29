# 运动与缓存

## 已烘焙的四键受力响应

刚性零件的拆装基准由父子变换和关键帧控制。四个弹簧座在各自的导向轨迹上另做单轴质量、弹性、阻尼和限位计算，模拟释放时的惯性回弹。每个键的质量、刚度、阻尼比、释放时间和初速见 contact_config.json。数值用于概念产品展示，未经实物测量。

求解器使用米、秒和千克。每帧 20 个子步，时间步为 1/480 秒。每步按支座和触点的距离计算弹性恢复力，按速度计算阻尼，先更新速度再更新位置，帽盖和底面限制行程。合拢时触点锁回座位。求解结果在 1 至 240 帧逐帧烘焙到 Key 1 至 4 的 spring contact 控制器 Z 偏移和对应弹簧曲线 Elastic response 形态键。原有 Released 仍可编辑，供改变导向位置。没有另外的布料、流体或刚体世界模拟。

contacts.csv 按四个按键各 240 帧记录。列出支座指令、触点实际抬升量、速度和相对指令的弹性偏差。二号键第 90 帧抬升约 13.665 mm，比指令多走 1.425 mm，第 93 帧少走 0.735 mm。切到第 179 帧检查装回。截图对照在 08_preview。

主工程内置结果，可以任意跳帧。若想改参数，请复制工程，复制件的根目录执行以下命令。它将重算 CSV 并把新的动画另存为 Rebaked.blend，保留主工程。

```text
blender -b --factory-startup 01_project/Pip04.blend -P 03_cache/bake_contacts.py -- --write
```

若从建模源程序开始，01_project/construct.py 先生成重建目录下的基础工程。把本目录复制到对应重建目录，再按上面的方法烘焙。

## 离线独立复算

在解压目录执行 `python 03_cache/offline.py`。需要 Python 3.9 或更新版，只有标准库，无需安装 Blender、NumPy、SciPy 或联网。以 guides.csv 前四列的实际导向和键帽限位为输入，按 contact_config.json 的四组质量、刚度、阻尼、释放与锁定参数，独立积分 960 行。输入单位为米，输出为毫米。默认先更新速度再更新位置。命令会比较 contacts.csv 报告、Blender 变换和形态键折算的位移。原生记录不参与积分。四个关键文件是 offline.py、guides.csv、contacts.csv 和 contact_config.json。可将这四个文件放在同一个文件夹内直接执行 `python offline.py`。

本次检查通过，所有位置与弹性差容差为 0.00001 毫米，速度容差为 0.0001 毫米/秒。二号键第 90 帧的弹性差为 +1.42507 毫米，第 93 帧为 −0.73521 毫米。第 179 帧为 0。仅验证离散模型及烘焙对应关系，不是对实物精度的声明。

可选的工程端读数命令为 `blender -b --factory-startup --disable-autoexec 01_project/Pip04.blend --python-exit-code 1 -P 03_cache/read_guides.py`。从原生文件重新导出 guides.csv 和 08_preview/build.json，无需保存工程。使用副本避免改动随附读数。第 5、6 列分别为真实座体附加 Z 与形态键等效位移，用作比较。若希望复算修改过的设计，可在另一个副本先改参数，按原有烘焙方式生成新工程，再对新工程取数并复算。
