# 显微成像标定 · Microscope calibration

**模拟项目。** 实验室正在校准一套测量微细线距的光学系统。静止标定片上有两条平行的竖直亮线。将入选帧从 8 张增加到 64 张，平均后的横向亮度曲线仍然只有一个宽峰。下一轮还值得继续加拍吗？

[采集记录](profiles.csv)包含同一视野的 80 条横向亮度剖面。曝光、焦距和增益固定，横向位移由独立标记估算。原流程只叠加位移绝对值不超过 0.15 像素的帧，按相同像素列取平均。

- `frame` 是采集序号，`included` 为 1 表示入选，为 0 表示被剔除。
- `dx_px` 是采样网格相对标定片的横向偏移。第 `i` 列的实际采样中心为 `i + dx_px`，单位为像素。
- `x_minus_2` 到 `x3` 是从第 −2 列到第 3 列的亮度读数，单位为任意单位。扣除背景后允许小幅负值。

## English

**Simulated project.** A lab is calibrating an optical system to measure fine line spacing. A stationary target has two bright vertical lines. Increasing the stack from 8 to 64 accepted frames still leaves a single broad peak in the mean horizontal intensity profile. Would recording more frames help?

[The acquisition log](profiles.csv) contains 80 horizontal profiles of the same field. Exposure, focus, and gain are fixed. An independent marker gives the horizontal offset. The current pipeline keeps frames within 0.15 pixels of the reference grid and averages each detector column.

- `frame` gives the acquisition order. The pipeline keeps frames marked `included=1` and discards those marked `included=0`.
- `dx_px` is the horizontal offset of the sampling grid relative to the target. Column `i` samples the position `i + dx_px` in pixels.
- `x_minus_2` through `x3` give intensities in arbitrary units for columns −2 through 3. Background subtraction can leave small negative values.
