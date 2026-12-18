# taihu-polder-wm-wg

太湖流域圩田水管理与治理的长时段历史研究。SP-07B 是两个历史事件组的方法试验。见 [阶段报告](docs/SP-07B_EMPIRICAL_PILOT_REPORT.md)。

使用 Python 3.10+ 与 lxml。仓库根目录下运行（PowerShell），将示例路径替换为含 01、02、03 三目录的归档根目录。

~~~powershell
$env:TAIHU_RAW='D:\example\原始资料库（SP-07）'
python -m pip install lxml
python src/pilot.py
python -m unittest discover -s tests -v
~~~

[总索引](data/registry/index.csv)保留原始相对路径、链接和摘要。脚本核验全部归档文件，解析其中四章。AI 选段和语义编码保存在 data/validation/seeds.csv。重跑覆盖派生证据、谱系、匹配及复算表，人工意见务必另存 data/validation/reviews.csv，以 evidence_id 连接。测试可直接使用现有产物。

B序号从1开始，在网页 DOM 顺序合并非表格 p 与 tr，含空段。引文删除空白，表格用 | 分格，保留空格位和原记符号。kind 区分事件、阶段、统计和制度叙述。observation_time 为记载所指时间，空白未知，web_date 仅为网页发布日，纸本出版年未核。X 与 V 各为一部书。对象表见 data/entities，阶段编码只是事件标识。仅限内部研究，索引含原件链接，分享前检查授权。
