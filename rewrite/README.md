# Be Water TG 新版源码（v2）

新版业务代码和中文控制台都在 `rewrite/`。仓库根目录下的 `main.py`、`run.bat`、`src/`、`ui/` 属于旧版。

这里说明如何从源码运行、测试和构建。**首次下载、安装、配置、升级和排障请看[根目录 README](../README.md)。**

## 当前状态

- 这份源码对应预发布 `v2.0.0-rc.3`。程序内部版本仍是 `2.0.0`，见 `bewater/models.py` 的 `VERSION`。
- 只做过离线测试、浏览器操作流程验证，以及在隔离数据目录下启动 Windows EXE 的冒烟测试。真实 Telegram/AI 动作和生产数据迁移还没验收。
- 旧版测试会写入默认相对路径 `state/be_water.db`。不要在含真实 `.env`、session 或数据库的目录运行旧版测试。本机源码目录里的旧库在保护检查中已发现差异；还没做只读对账，业务影响不明。

## 目录

```text
rewrite/
├── main.py                 本机 Waitress 入口：单实例锁、日志、升级准备
├── bewater/
│   ├── app.py              Flask 路由、配置读写、快照与安全头
│   ├── runtime.py          任务线程、启动/暂停/停止、认证挑战
│   ├── engine.py           三业务调度、统一外发门禁、额度与恢复
│   ├── config.py           settings.json 校验、版本保护、旧 .env 导入
│   ├── store.py            SQLite 表、预留、审计、抽奖与清理
│   ├── telegram.py         Telethon 适配、身份解析、动作执行
│   ├── conversation.py     普通参与候选与冷场判断
│   ├── lottery.py          扫描、发现、复核与受限执行
│   ├── policy.py           概率、安全暂停、抽奖白名单与截止解析
│   ├── content.py          AI 请求边界与 TXT 消息库
│   ├── upgrade.py          升级准备与消息导入
│   ├── runtime_migration.py 旧运行数据迁移与阻断
│   └── legacy.py           旧 SQLite 事实导入
├── templates/index.html    七个中文页面
├── static/app.js|app.css   控制台前端
├── tests/                  匿名 pytest 与浏览器回归脚本
├── build.py                Windows 目录 EXE、ZIP、SHA256SUMS 与回环冒烟
├── compare.py              新旧同口径反例（需要旧版源码）
├── pyproject.toml          runtime/dev/build 三组依赖，Python >=3.11,<3.12
└── uv.lock                 独立锁文件
```

## 运行

要求：Windows、Python 3.11、[uv](https://docs.astral.sh/uv/)。

```bash
uv sync --project rewrite --all-groups
```

在仓库根目录双击 `start-v2.bat`，或执行：

```bash
uv run --project rewrite --frozen --group runtime python rewrite/main.py
```

启动后，在浏览器打开 `http://127.0.0.1:5000`。打开页面或保存设置都不会连接 Telegram，只有点“开始”才会连接。正式运行时，数据保存在 `%LOCALAPPDATA%\BeWaterTG`，不放在程序目录里。

先退出正在运行的版本，再启动另一版。新旧版的正式入口共用 Windows 应用互斥体，后台还会按账号与数据库的组合加锁。

## 测试

新版测试不用真实账号：`tests/conftest.py` 把 `LOCALAPPDATA` 指向临时目录，拦截真实网络连接；Telegram 由测试替身模拟。

在仓库根目录执行：

```bash
uv run --project rewrite --all-groups pytest -c rewrite/pytest.ini rewrite/tests -q
```

旧版测试不在本目录。因为它会按默认相对路径写库，只能在干净克隆或不含真实运行数据的源码副本里单独跑。

`compare.py` 会同时导入新旧实现，只适合在保留旧版源码和根项目依赖的仓库里跑：

```bash
uv run --all-groups python rewrite/compare.py
```

脚本用同样的缺陷用例对照新旧版结果，不能用来评估性能、成熟度或完整功能。

## 构建 Windows 包

```bash
uv run --project rewrite --frozen --all-groups python rewrite/build.py
```

构建脚本只能在 Windows 上运行。它用 PyInstaller `--onedir` 打包 `templates/`、`static/`、`messages.txt` 和 `settings.example.json`，再用隔离的数据目录启动 EXE。冒烟测试确认健康接口返回的 `version` 为 `2.0.0`、静态资源能加载、第二个实例会退出、没有创建 Telegram session、退出后端口释放。最后生成完整目录、ZIP 和 `SHA256SUMS.txt`。

构建产物放在仓库内的私有目录 `.hermes/rewrite/release/`。里面可能还有旧版回退资料和本机验证数据，**不要上传或提交整个目录**。对外发布只用审计过的 `BeWaterTG-win64.zip` 和 `SHA256SUMS.txt`。

## 发布流程

推送 `v2.*` 标签后，`.github/workflows/windows-release-verify.yml` 会在 Windows 和 Python 3.11 下运行新旧版测试，构建新版包并上传到预发布草稿。维护者下载并核验后再公开。具体步骤和条件以工作流文件为准。CI 通过不等于真实 Telegram/AI 动作或生产数据迁移通过验收。

## 数据与迁移

- 保存新版配置只写 `config/settings.json`。旧 `config/.env` 可用来导入初始配置，保存时不会覆盖或删除它。
- 新版继续使用固定位置的 `state/be_water.db`，在同一个库里新增 `bw_` 表并保留旧表。旧授权群的许可需要重新确认。
- 如果旧版改过数据库路径，新版可能阻断启动。遇到阻断，按根目录 README 的步骤把旧库手动复制到固定位置。新版不会自动搬完所有旧状态，也不会替你备份整个运行目录。
- 升级前先停止任务、退出后台，再复制整个运行目录做备份。降级时不要用升级后的库覆盖旧备份。

完整步骤、备份和风险说明见[根目录 README](../README.md)的“从旧版升级”“备份与恢复”。

## 文档边界

`docs/rewrite/` 下的验收记录只说明当时验证了什么，不代表本次 RC 的发布承诺。不能拿这些记录代替真实账号、真实 AI 和生产数据迁移的验证。
