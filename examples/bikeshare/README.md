# 早高峰补车 · Morning bike allocation

**模拟项目。** 地铁东、西两个出口的单车站相距约 350 米。调度组每天能投放的车数有限，目前按过去四周各站早高峰借车量分配。西口的订单更多，下周该继续给西口多配车吗？

- [借车记录](departures.csv)按出发站汇总。每行是从该时刻起 5 分钟内成功借车的次数，不含还车和调度。
- [库存快照](inventory.csv)记录该时刻两个站点可供租借的车辆数。两站均正常营业，期间可以还车、补车。

两份表覆盖连续四周的 20 个工作日，每天当地时间 07:30 至 09:00。没有乘客标识、失败的借车尝试或客流记录。

## English

**Simulated project.** Two bike stations at opposite exits of a metro stop are about 350 m apart. The team allocates a fixed fleet based on four weeks of morning checkouts. The west exit has more trips. Should it get more bikes next week?

- [Departures](departures.csv) count successful checkouts by station in the five minutes starting at each timestamp. Returns and operator transfers are excluded.
- [Inventory](inventory.csv) gives the number of bikes available to rent at that instant. Both stations are open. Riders can return bikes and operators can restock them.

Both tables cover 20 weekdays over four weeks from 07:30 to 09:00 local time. Rider IDs, unsuccessful attempts, and passenger counts are unavailable.
