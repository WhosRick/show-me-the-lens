# Show Me the Lens：FITS 缩略图和目录维护

这套代码面向本地审阅副本和 Linux 批处理，不依赖 GUI，不需要把 FITS 上传到 GitHub。已发布版本中只应存放 PNG 和来源 JSON。旧缓存按只读使用，不改目录名，不清理，不覆盖。默认不联网，也不会提交、推送或发布。

## 在上师运行

先进入解压后的 site 目录。用现有的 Python 3.10+ 环境；若缺依赖，建议在自己的 Conda/venv 中安装：
```bash
python -m pip install -r work/thumbs/requirements.txt
```

先试一张。默认找 `$HOME/汇总网站/review_outputs/mast_cache_qso`；若你上师服务器上的旧缓存不是这个位置，用实际路径覆盖。
```bash
SMTL_CACHE_DIR="$HOME/汇总网站/review_outputs/mast_cache_qso" \
  bash work/thumbs/run_shnu.sh --target wgd2038-4008
```

先做缺图清单，再查询指定条目的候选档案；查询只返回候选，不把「附近有一张图」当成已覆盖。
```bash
python work/thumb_catalogue.py inventory --out review_outputs/thumbnail-inventory.csv
python work/thumb_catalogue.py discover --id wgd2038-4008 \
  --out review_outputs/mast-candidates.json
```

现有缓存没有文件时，可显式开启公开档案按字节范围读取：
```bash
bash work/thumbs/run_shnu.sh --remote --target sn-winny --target sn-2025mkn
```
不带 `--target` 则处理清单中全部配置过的条目。默认每次最多并行两路，可用 `SMTL_JOBS=1` 降低网络压力。输出在 `review_outputs/generated_thumbnails/`，包含每条的 `.png`、来源 `.json` 与 `run-report.json`；未通过的条目不写新图，也不覆盖网站现有图。非零退出码意味着本批至少有一条没过关；检查报告，不必重跑已经通过的项目。在线读取只读未压缩 FITS 的必要头和像素行，不下载整幅马赛克。如果档案不支持 Range 或 FITS 压缩，先把同名数据放入你自己的缓存目录再离线跑。

人工看过结果后，才把指定条目写入站点副本：
```bash
python work/thumb_catalogue.py export --generated review_outputs/generated_thumbnails \
  --id wgd2038-4008
```
这个命令同步更新 `data/systems.json` 和 `assets/js/data.js`，不推送。先用 `python -m http.server 8000` 在本机查看并检查差异。目录里的 MAST 搜索位置和缩略图裁剪中心是两个字段，不要互相覆盖。

## 它检查什么

- 每个通道依 FITS WCS 重投影到同一 ICRS TAN 天球网格，北上东左；检查中心、四角和边中点的往返误差；同时查整张网格的有限值、WHT/WMAP 和可用的 DQ 掩膜。默认要求 98.5% 共同有效覆盖，并检查清单里指定的各像位置。
- 3 个真实波段才组成 RGB，按波长从短到长放入 B/G/R。不拿第三个通道凑色；2 个真实波段并排展示，1 个波段灰度。每个通道独立用 asinh 拉伸，是阅图用合成，**不是测光、颜色测量、PSF 匹配或科学建模输入**。同波段可由显式列出的同单位已对齐产品拼接，只对重叠有效像素取均值，不能代替科研级 drizzle。
- WCS 自洽不保证不同观测实测无偏。可为某个波段提供有出处的平移 `wcs_offset_arcsec`（东、北，角秒）；`anchors` 对指定孤立点源比较跨波段中心；不要按整幅图互相关盲移，避免把变色的星系弧误当作偏差。J1001 使用 A/B 做独立中心核对。
- `transient_field` 必须提供观测历元来源，默认拒绝日期未知或跨越 3 天的拼图；`host_field` 明确只显示宿主或星场。合成图本身不证明超新星在哪个像出现。各条目的使用波段、来源与角尺度可在详情页打开。
- `work/thumbs/manifest.json` 是配置示范和本次实际选品记录，不是全库自动授权列表。添加新条目时先核查真实天区、所需像坐标、仪器、历元和波段组合。没有经过这些检查的条目保持「暂无核验观测图」；不会退回其他天体的示意 SVG。历史已有的未重做面板标为「既有观测图」。

站点只读预览与程序回归已独立测试；上师本地缓存文件名、共享权限和出网速度应以那台机器实测为准。

## 批量补图与 Euclid DR1-Foundation

三条批处理链路分别生成报告，审阅通过后才用 export 进入网站。

1. 从 CASTLES 官网下载其公开的 FITS 压缩包。运行 thumb_castles.py；用 CASTLES 条目与 J2000 坐标匹配、WCS 同网格裁剪，不能验证跨波段共同紧致源时降为单波段，不强行拼色。旧 FITS 没有现代权重图时，在来源 JSON 标明。
2. 对 Euclid 的既有目录匹配，运行 thumb_euclid.py，清单见 euclid-dr1-foundation.json。公开 Wide 和 Deep 足迹检测到 6 个现有目录位置，DES J0408 已有 HST 图，另外 5 个补入 Euclid。按同一 tile、同一观测组取 VIS/J/H 和对应 RMS、FLAG；有效覆盖使用 RMS（排除无权重哨兵），FLAG 是多曝光 OR 汇总，只作为显示诊断，不当成必须全零的筛选。VIS/NISP 分辨率不同，色彩独立拉伸，只供展示。数据源：Euclid DR1-Foundation（ESA，NASA/IPAC IRSA 镜像）；产品说明见 https://euclid.esac.esa.int/dr/dr1/dpdd/merdpd/dpcards/mer_bksmosaic.html 。
3. 其余条目用 thumb_context.py 从 Legacy Surveys、Pan-STARRS1 或 DSS2 取得真实坐标周围的 FITS 定位图。它不是高分辨率透镜像图，不用来确认多重像。前两步出图后，用 --exclude-report 跳过已经完成的条目；也可用 --target 试单条。

Euclid ECLIPSE 是单独发布的候选表，不等于新确认的透镜类星体或透镜超新星；不自动把整张候选表并进本站，也不改现有候选的认证状态。站点「天空定位图」和「Euclid DR1」筛选可分别查看。
