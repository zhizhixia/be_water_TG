"""定义新版共用的路径、群身份、消息、动作和业务错误。"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

SHANGHAI = ZoneInfo("Asia/Shanghai")
VERSION = "2.0.0"


def now() -> datetime:
    """返回上海时区当前时间。"""
    return datetime.now(SHANGHAI)


@dataclass(frozen=True)
class Paths:
    """分别保存程序资源目录和用户数据目录。"""

    resources: Path
    data: Path

    def prepare(self) -> None:
        """创建缺失的运行子目录，不改动已有文件。"""
        for name in ("config/messages", "state", "session", "logs", "backups"):
            (self.data / name).mkdir(parents=True, exist_ok=True)

    @property
    def config(self) -> Path:
        """返回新版设置文件路径，与旧 .env 分开。"""
        return self.data / "config/settings.json"

    @property
    def database(self) -> Path:
        """返回固定 SQLite 路径；新版在同一个库里写 bw_ 表，旧表保留供导入。"""
        return self.data / "state/be_water.db"

    @property
    def resource_dir(self) -> Path:
        """返回消息读取器查找内置 TXT 的资源目录。"""
        return self.resources

    @property
    def data_dir(self) -> Path:
        """返回用户运行数据目录，与 data 相同。"""
        return self.data

    @property
    def env_path(self) -> Path:
        """返回数据目录下的旧 .env 路径，用于迁移和初始配置读取。"""
        return self.data / "config/.env"

    @property
    def state_db_path(self) -> Path:
        """返回旧库迁移的固定目标，与 database 相同。"""
        return self.database

    @property
    def sender_session_path(self) -> Path:
        """返回旧登录会话的迁移目标，与 session 相同。"""
        return self.session

    @property
    def messages_dir(self) -> Path:
        """返回用户可编辑的 TXT 消息目录。"""
        return self.data / "config/messages"

    @property
    def logs_dir(self) -> Path:
        """返回轮转日志目录。"""
        return self.data / "logs"

    @property
    def backups_dir(self) -> Path:
        """返回用于存放数据库备份和迁移记录的目录。"""
        return self.data / "backups"

    def ensure_directories(self) -> None:
        """按旧目录初始化接口调用 prepare。"""
        self.prepare()

    @property
    def session(self) -> Path:
        """返回 Telethon 登录会话路径，也是旧会话文件迁入的位置。"""
        return self.data / "session/sender_session.session"


@dataclass(frozen=True)
class Identity:
    """群配置别名与 Telegram marked ID 的对应关系。"""

    ref: str
    peer_id: int
    title: str
    username: str | None = None


@dataclass(frozen=True)
class Button:
    """保存不可变的按钮快照；回调数据只供内部使用，不得放进公开响应。"""

    text: str
    kind: str
    data: bytes = field(default=b"", repr=False)


@dataclass(frozen=True)
class Message:
    """保存普通参与和抽奖共用的 Telegram 消息快照。"""

    peer_id: int
    id: int
    text: str
    date: datetime
    sender_id: int | None = None
    own: bool = False
    reply_to: int | None = None
    buttons: tuple[tuple[Button, ...], ...] = ()
    pinned: bool = False
    source: str = "recent"


@dataclass(frozen=True)
class Action:
    """描述发送文本、回复或按钮回调；回调按原消息 ID 和按钮行列定位。"""

    kind: str
    message_id: int
    text: str = ""
    row: int | None = None
    column: int | None = None


class DomainError(ValueError):
    """交给网页接口显示的业务错误。"""

    def __init__(self, message: str, field: str = "", status: int = 422) -> None:
        """记录错误提示、字段名和 HTTP 状态码；调用方不得把凭据放进提示。"""
        super().__init__(message)
        self.field = field
        self.status = status
