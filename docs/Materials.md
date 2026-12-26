# 设计依据、素材来源和限制

Meridian 是架空的永久月面站。场景采用米制。坐标北为 +Y、东为 +X、上为 +Z。所有外墙、地面、内舱、地球、灯和相机共享同一三维场景，材质表面信息附着于实物。宣传图、照片和机位投影没有用作背景。

## 现实依据如何进入工程

| 参考 | 在场景里的做法 |
| --- | --- |
| [NASA 月面技术研究](https://www.nasa.gov/lunar-surface-technology/)、[原位资源利用概述](https://www.nasa.gov/overview-in-situ-resource-utilization/) | 分开设置月壤采集、筛分转运、热处理、分离、储存和用能区。转运桥跨越主要道路。近端压力舱、辐射遮挡层和检修夹层可分别查看。 |
| [NASA 月壤模拟物制氧演示](https://www.nasa.gov/centers-and-facilities/nasa-successfully-extracts-oxygen-from-lunar-soil-simulant/)、[IPEx 挖掘研究](https://www.nasa.gov/infrastructure-pilot-excavator/) | 制氧演示说明工序的可视化依据。架空工厂采用熔融月壤电解构想，双鼓挖掘设备、料斗、输送线、分离塔和低温储罐都是重新设计的远期工业装备。未将不同工艺的试验结果当作本工厂的性能数据。 |
| [NASA 垂直太阳能阵列研究](https://ntrs.nasa.gov/api/citations/20240004914/downloads/VSAT%20Mechanisms%20Abstract%2020240418.pdf#page=1) | 电池阵列抬离地表，由可转动的桁架和展开卷筒承托。建筑群所需的体量、驱动形式、展开跨度是创作取舍。散热片以独立管廊和冷却回路连接。 |
| [NASA 着陆面材料与喷流试验](https://ntrs.nasa.gov/citations/20210022503)、[着陆面原位施工研究](https://ntrs.nasa.gov/citations/20210020967) | 旧坪和新港采用不同铺块排列，拼缝局部崩边。处理喷流作用区、轮转向磨损和压实肩部，北港分段堆土并设置内衬。当前为停泊卸载状态，没有发动机点火或悬空扬尘。 |
| [NASA 月球地出摄影](https://science.nasa.gov/resource/image-earthrise/)、[USGS 月球朗伯模型](https://isis.astrogeology.usgs.gov/8.1.0/Application/presentation/PrinterFriendly/photemplate/photemplate.html)、[月面冲日研究](https://ntrs.nasa.gov/citations/19930054699) | V10 按 384400 公里和约 6378 公里等比缩到千分之一，地球采用距离 384.4 公里、赤道半径 6.378137 公里的旋转椭球，中心位于北偏东 8°、高度 10°。和地面共用太阳，太阳角直径 0.533°，另有覆盖约 1.9° 的弱地照。黑场无大气透视。月壤按入射、出射、相角作有界近似。拍摄时间、地球方位与云况没有绑定到某天的星历。 |
| [Cassini 隔热毯](https://science.nasa.gov/mission/cassini/thermal-blankets/)、[OPALS 隔热毯](https://science.nasa.gov/photojournal/opals-thermal-blankets/) | 在毯片、边缘压条、接件、缝线和穿透口之间建立真实厚度关系，不同毯片采用不同的起伏和张力。座脚、扶手及下部接头单独考虑粘附月尘。 |
| [空间站货运袋](https://www.nasa.gov/image-article/nasa-astronaut-shane-kimbrough-unpacks-cargo-bags/)、[史密森尼航天面罩藏品](https://3d.si.edu/object/nasm_A19730040001) | 观察软包受束带压缩的褶线、遮阳片分段、枢轴及颈圈位置。舱内设备、工具、面罩及光学仪器均重新建模。没有使用博物馆的网格文件。 |

## 工程内附外部数据

- [LROC NAC 第谷中央峰](https://data.lroc.im-ldi.com/lroc/view_rdr_product/NAC_DTM_TYCHOPK) 与 [阿波罗 17 区域](https://data.lroc.im-ldi.com/lroc/view_rdr_product/NAC_DTM_APOLLO17)，NASA / GSFC / Arizona State University。两块立体测高网格经过裁剪、降采样、局部转向、比例变化和地形过渡。现场坐标属于虚构盆地，不能用来复原原址或导航。
- **Earth Daymap 和 Earth Clouds**，来源 [Solar System Scope](https://www.solarsystemscope.com/textures/)，作者 Solar System Scope，使用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。工程内的 day.jpg 和 clouds.jpg 保留原图内容。材质节点合成地表与云层，调整色调和边缘反射，光照和相位由场景计算。
- [Moon 01](https://polyhaven.com/a/moon_01) 和 [Moon Dusted 02](https://polyhaven.com/a/moon_dusted_02)，[Poly Haven Lunar Landscape](https://polyhaven.com/collections/moon)，[CC0](https://polyhaven.com/license)。Spaceport Rostock 实验室的模拟月壤扫描。采用 3.10 米和 0.40 米两种表面尺寸，以漫反射、法线及高度信息调节真实网格和表面。它们并非从月球带回的样本。文件名中的 diff、disp 和 nor_gl 分别为基色、高度和 OpenGL 法线。
- [Metal009](https://ambientcg.com/a/Metal009)、[SurfaceImperfections003](https://ambientcg.com/a/SurfaceImperfections003)、[014](https://ambientcg.com/a/SurfaceImperfections014)、[015](https://ambientcg.com/a/SurfaceImperfections015)，ambientCG，[CC0](https://docs.ambientcg.com/license/)。按物体尺度投射为磨耗、灰尘掩模及表面微起伏。

## 场景成立的条件

开放的摄影通路处于无人、等压、放空检修状态，监测、工作灯和部分装置仍然通电。在有人常压作业时，舱门需要关闭并按气闸程序工作。片中 FPV 表示摄影机的运动和光学，月外真空不支持旋翼飞行。镜头没有实体飞行器、喷流、推进剂轨道或动力学认证。基地没有进行承压、月震、辐射输运、推进羽流安全距离、氧产量或热平衡的工程验算。

几何、设备和机构是面向自由换机位的摄影模型。打开的舱、主通路和桥梁可穿行。密封机柜、罐、受保护的工业容器与关闭的住房端盖只建到从外部检修能看见的深度。高程、光学和材质的测量依据与创作部分在各分项记录中另列。


## 新增山壁和相机读出

- [LROC NAC DTM · Aristarchus Crater SW Rim](https://data.lroc.im-ldi.com/lroc/view_rdr_product/NAC_DTM_ARISTARCH14_E224N3123)，NASA / GSFC / Arizona State University。输入为 [NAC_DTM_ARISTARCH14_E224N3123.IMG](https://pds.lroc.im-ldi.com/data/LRO-L-LROC-5-RDR-V1.0/LROLRC_2001/DATA/SDP/NAC_DTM/ARISTARCH14/NAC_DTM_ARISTARCH14_E224N3123.IMG)，原始格距 4 米。按从 0 开始的索引截取 256 至 2303 行和 320 至 2449 列，2,048 × 2,130，缺测 0，转存为 0.25 米一档的行差分。约等比缩放至原尺寸的 42.8%，旋转、平移及边缘混合后用于北壁。本项目合并多个真实地区地形构成一个虚拟地点，不对应单一实地坐标。
- [LROC · Crater Debris](https://www.lroc.im-ldi.com/images/663) 与 [Tycho](https://lroc.im-ldi.com/images/162) 用于观察山壁崩塌、坡脚碎屑和撞击后形态。小坑群和局部障碍物为本项目创作。
- [Blender Cycles Motion Blur](https://docs.blender.org/manual/en/latest/render/cycles/render_settings/motion_blur.html) 的逐行读出参数是连续运动模糊与纯逐行效应之间的比例，工程取 0.777。相机没有指定实物传感器型号，读出与高光响应为光学近似。


## 取土与送料

[NASA IPEx](https://www.nasa.gov/infrastructure-pilot-excavator/) 探索了月面双向反力和滚筒挖掘，[滚筒试验](https://www.nasa.gov/wp-content/uploads/2024/07/asce-es-2022-isru-pilot-excavator-bd-scaling.pdf) 和 [TRL 5 设计说明](https://www.nasa.gov/wp-content/uploads/2024/08/ascend24-ipex-trl-5-design-overview.pdf) 给出设备原理和试验背景。参考其前后对置滚筒思路独立设计较大型采掘车。铸造线、封闭输送机和多级工作面的体量为常驻基地设想，未从试验数据外推产能。V7 调整了北壁的整体缩放，实际网格横向比例约为 1.95 米 / 4 米，高向为 0.489。


## 受控摄影序列与亚网格细节

[LROC Apollo 17 Photometry Site](https://data.lroc.im-ldi.com/lroc/view_rdr/NAC_PHO_E199N0308) 包含不同观测角度对同一地形的测量。影像源为 NASA / GSFC / Arizona State University，配准方法参见 [Martin、Boyd、Robinson 与 LROC 团队，2018](https://www.hou.usra.edu/meetings/lpsc2018/pdf/1621.pdf)。从该站点的观测记录中选取以下产品的局部原始浮点数据。

| 影像 ID | 原始米/像素 | 带方向的入射角 | 主要用途 |
|---|---:|---:|---|
| [M180966380L](https://pds.lroc.im-ldi.com/data/LRO-L-LROC-5-RDR-V1.0/LROLRC_2001/DATA/SDP/NAC_PHO/E199N0308/NAC_PHO_E199N0308_M180966380L.IMG) | 1.3 | −69.55° | 西侧光照 |
| [M192753724L](https://pds.lroc.im-ldi.com/data/LRO-L-LROC-5-RDR-V1.0/LROLRC_2001/DATA/SDP/NAC_PHO/E199N0308/NAC_PHO_E199N0308_M192753724L.IMG) | 1.3 | +70.27° | 东侧光照 |
| [M1162255356L](https://pds.lroc.im-ldi.com/data/LRO-L-LROC-5-RDR-V1.0/LROLRC_2001/DATA/SDP/NAC_PHO/E199N0308/NAC_PHO_E199N0308_M1162255356L.IMG) | 1.2 | −28.59° | 较高太阳的表面明度 |
| [M1164610707R](https://pds.lroc.im-ldi.com/data/LRO-L-LROC-5-RDR-V1.0/LROLRC_2001/DATA/SDP/NAC_PHO/E199N0308/NAC_PHO_E199N0308_M1164610707R.IMG) | 1.1 | +22.32° | 交叉消减坡度明暗 |

基于 PDS 标签中的投影偏移做双线性重采样，共同网格左上角为投影坐标（−4252368，607431）米，1,280 × 1,280，间距 1.3 米。用相反方向的低太阳影像之差与和的比值估计东西坡度，按朗伯和 Lommel-Seeliger 混合响应线性化。在频域积分并抑制长波漂移，用两幅高太阳影像估计地表相对亮度，削弱整体光照梯度。南北向的坡度约束弱，深阴影和饱和处可能残留方向性，计算只用于小尺度起伏和反射差异。地貌和照明的主体分别来自网格与场景灯光。

两张 16 位数据图在建模时采样到地形顶点。近山保持米级量纲，远山再做缩放、旋转和低频变形以适应当前网格。此处没有测绘级精度，也没有从摄影机坐标去投影天空或山体。为服从作业面和已有纵断面，车道与中继站附近保留人工整平。

薄膜的额外细节来自本工程的周期性压缩膜片数值模型。两轴给定不同收缩，考虑弹簧边长和简化弯曲刚度，细化到 320 × 320 后转为局部高度，叠加到每片立体隔热毯上。膜片只用于反光细节，不能用于材料受力预测。


## V9 相位响应与仪器页面

在原有冲日项和有界 Lommel–Seeliger 混合上，采用 [Hicks 等，2011，表 2](https://agupubs.onlinelibrary.wiley.com/doi/full/10.1029/2010JE003733) 580.76 nm 非月海曲线的相对变化。只在 24° 至 90° 内用六次拟合，保留一部分粗糙漫反射，区间以外用创作性延伸。该比例不是完整的光度反演。另参考 [LROC 的月面反射参数研究](https://agupubs.onlinelibrary.wiley.com/doi/10.1002/2013JE004580) 与 [阿波罗 17 号实拍和轨道对照](https://svs.gsfc.nasa.gov/4302/)。大厅 XRF 示意峰位参考 [LBNL X-Ray Data Booklet](https://xdb.lbl.gov/xdb.pdf#page=35)，界面和仪器数据均为模拟。

## 阿波罗月岩扫描

[NASA Astromaterials 3D 使用与署名说明](https://ares.jsc.nasa.gov/astromaterials3d/faqs.htm) 将数据列为公有领域。三维重建数据来自 NASA Acquisition & Curation Office 的 Astromaterials 3D 项目，由 Lunar Sample Laboratory Facility 制作。经费来自 NASA Planetary Data Archiving, Restoration, and Tools Program，项目号 15-PDART15_2-0041。NASA 不参与本片制作或背书。

| 样品 | 采集区与类型 | 三角面 |
| --- | --- | ---: |
| [60639,0](https://ares.jsc.nasa.gov/astromaterials3d/sample-details.htm?sample=60639-0) | 阿波罗 16 号，笛卡尔高地，月壤角砾岩 | 200000 |
| [67016,2](https://ares.jsc.nasa.gov/astromaterials3d/sample-details.htm?sample=67016-2) | 阿波罗 16 号，北射纹坑，碎屑角砾岩 | 100000 |
| [70017,8](https://ares.jsc.nasa.gov/astromaterials3d/sample-details.htm?sample=70017-8) | 阿波罗 17 号，陶拉斯–利特罗谷，高钛玄武岩 | 99722 |
| [78236,0](https://ares.jsc.nasa.gov/astromaterials3d/sample-details.htm?sample=78236-0) | 阿波罗 17 号，北山群，受冲击苏长岩 | 100960 |

对公开网页分辨率的 OBJ 以米为单位重新居中，保留所有三角面。从实验室图像中提取相对局部均值的灰度变化，按 UV 和相邻面分摊到顶点。该处理只能削弱原照明，未做光谱反演。研究舱内按样品实物比例陈列。室外 20 块岩石使用改过尺寸、角度与埋深的几何实例，用作虚构场址的岩石形态参考。

## V11　扰动层与作业痕迹

[NASA《阿波罗 17 号初步科学报告》第 8 章，土壤力学](https://www.nasa.gov/wp-content/uploads/static/history/alsj/WOTM/a17psr_Section8_SoilMechanics.pdf#page=2)的图 8-1 至 8-3 及邻近说明记录了不同地点轮迹、脚印的深浅差异和受扰地表的明暗变化。项目用连续地形上的不同压实度、错位旧轮迹及观察角度变化来表现这种现象。这里的数值按场景做了视觉调整，没有反演特定着陆点的土壤参数。

山坡和转向土块复用上表四件样品的形状，经简化、缩放、转动和局部埋设后作为地貌参考。米级岩块不是实际返回样品的尺寸。工程中 48 米口径天线、起重设备和维护流程均为场景设计，没有做热力、载荷和生产能力认证。
