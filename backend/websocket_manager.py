"""
Production-grade WebSocket real-time infrastructure.
Enables live monitoring, alerts, and activity streaming with connection pooling
and event broadcasting.
"""

import inspect
import json
import logging
from dataclasses import asdict, dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, Optional, Set
import uuid

logger = logging.getLogger(__name__)


# ============================================================================
# ENUMS & DATA CLASSES
# ============================================================================

class MessageType(str, Enum):
    """WebSocket message types"""
    # Connection
    CONNECT = "connect"
    DISCONNECT = "disconnect"
    PING = "ping"
    PONG = "pong"

    # Real-time updates
    RESOURCE_UPDATE = "resource_update"
    COST_UPDATE = "cost_update"
    ANOMALY_DETECTED = "anomaly_detected"
    ANOMALY_ALERT = "anomaly_alert"
    ALERT = "alert"
    SECURITY_FINDING = "security_finding"
    SECURITY_ALERT = "security_alert"

    # Activity
    ACTIVITY_LOG = "activity_log"
    AI_MESSAGE = "ai_message"

    # Errors
    ERROR = "error"
    UNAUTHORIZED = "unauthorized"


@dataclass
class WebSocketMessage:
    """Standardized WebSocket message supporting both `type` and `message_type`."""
    data: Dict[str, Any] = field(default_factory=dict)
    type: Optional[str] = None
    message_type: Optional[Any] = None
    user_id: Optional[str] = None
    timestamp: datetime = field(default_factory=datetime.utcnow)
    message_id: Optional[str] = None

    def __post_init__(self):
        resolved = self.message_type if self.message_type is not None else self.type
        if isinstance(resolved, Enum):
            resolved_str = resolved.value
        else:
            resolved_str = str(resolved) if resolved is not None else MessageType.RESOURCE_UPDATE.value

        self.type = resolved_str
        if self.message_type is None:
            try:
                self.message_type = MessageType(resolved_str)
            except ValueError:
                self.message_type = resolved_str

        if not self.message_id:
            self.message_id = str(uuid.uuid4())

    def to_json(self) -> str:
        """Convert to JSON for transmission."""
        msg_type = self.message_type.value if isinstance(self.message_type, Enum) else str(self.type)
        payload = {
            "type": msg_type,
            "message_type": msg_type,
            "data": self.data,
            "timestamp": self.timestamp.isoformat(),
            "message_id": self.message_id,
        }
        if self.user_id is not None:
            payload["user_id"] = self.user_id
        return json.dumps(
            payload,
            default=lambda obj: obj.isoformat() if isinstance(obj, datetime) else str(obj),
        )

    @classmethod
    def from_json(cls, json_str: str) -> "WebSocketMessage":
        """Create from JSON."""
        data = json.loads(json_str)
        raw_type = data.get("message_type") or data.get("type")
        try:
            enum_type: Any = MessageType(raw_type)
        except (ValueError, TypeError):
            enum_type = raw_type
        ts_raw = data.get("timestamp")
        timestamp = datetime.fromisoformat(ts_raw) if ts_raw else datetime.utcnow()
        return cls(
            type=str(raw_type) if raw_type else None,
            message_type=enum_type,
            data=data.get("data", {}),
            user_id=data.get("user_id"),
            timestamp=timestamp,
            message_id=data.get("message_id"),
        )


@dataclass
class ResourceUpdate:
    """Real-time resource update."""
    resource_id: str
    resource_type: str
    status: str
    region: str = "us-east-1"
    metrics: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.utcnow)


@dataclass
class CostUpdate:
    """Real-time cost update."""
    account_id: str
    service: str = "Total"
    cost_usd: float = 0.0
    trend_percent: float = 0.0
    current_cost: float = 0.0
    previous_cost: float = 0.0
    trend: str = "stable"
    timestamp: datetime = field(default_factory=datetime.utcnow)


@dataclass
class AnomalyAlert:
    """Anomaly detection alert."""
    anomaly_id: str
    anomaly_type: str
    severity: str
    description: str
    resource_id: str = ""
    title: str = ""
    timestamp: datetime = field(default_factory=datetime.utcnow)


@dataclass
class SecurityAlert:
    """Security finding alert."""
    finding_id: str
    severity: str
    title: str
    description: str
    resource_id: str = ""
    timestamp: datetime = field(default_factory=datetime.utcnow)


# ============================================================================
# CONNECTION MANAGER
# ============================================================================

class ConnectionManager:
    """
    Manages WebSocket connections with connection pooling,
    user-based routing, broadcast capabilities, and cleanup.
    """

    def __init__(self):
        self.active_connections: Dict[str, Set[Any]] = {}
        self.connection_user_map: Dict[str, str] = {}
        self.handlers: Dict[str, Callable] = {}

    def connect(self, user_id: str, websocket: Any) -> str:
        """Register new connection."""
        connection_id = str(uuid.uuid4())
        if user_id not in self.active_connections:
            self.active_connections[user_id] = set()
        self.active_connections[user_id].add(websocket)
        self.connection_user_map[connection_id] = user_id
        logger.info(f"User {user_id} connected. Total connections: {len(self.active_connections[user_id])}")
        return connection_id

    def disconnect(self, user_id: str, websocket: Any) -> None:
        """Unregister connection."""
        if user_id in self.active_connections:
            self.active_connections[user_id].discard(websocket)
            if not self.active_connections[user_id]:
                del self.active_connections[user_id]

        connection_id = next(
            (cid for cid, uid in self.connection_user_map.items() if uid == user_id),
            None,
        )
        if connection_id:
            del self.connection_user_map[connection_id]
        logger.info(f"User {user_id} disconnected")

    async def _deliver(self, websocket: Any, payload: str) -> None:
        if hasattr(websocket, "send_text"):
            result = websocket.send_text(payload)
            if inspect.isawaitable(result):
                await result
        elif hasattr(websocket, "send"):
            result = websocket.send(payload)
            if inspect.isawaitable(result):
                await result

    async def send_personal(self, user_id: str, message: WebSocketMessage) -> None:
        """Send message to specific user."""
        if user_id not in self.active_connections:
            logger.warning(f"User {user_id} has no active connections")
            return

        payload = message.to_json()
        disconnected = set()
        for websocket in list(self.active_connections[user_id]):
            try:
                await self._deliver(websocket, payload)
            except Exception as e:
                logger.error(f"Error sending message to user {user_id}: {str(e)}")
                disconnected.add(websocket)

        for ws in disconnected:
            self.disconnect(user_id, ws)

    async def broadcast(self, message: WebSocketMessage, exclude_user: Optional[str] = None) -> None:
        """Broadcast message to all connected users."""
        payload = message.to_json()
        for user_id, connections in list(self.active_connections.items()):
            if exclude_user and user_id == exclude_user:
                continue

            disconnected_conns = set()
            for websocket in list(connections):
                try:
                    await self._deliver(websocket, payload)
                except Exception as e:
                    logger.error(f"Error broadcasting to user {user_id}: {str(e)}")
                    disconnected_conns.add(websocket)

            for ws in disconnected_conns:
                self.disconnect(user_id, ws)

    async def broadcast_to_group(
        self,
        user_ids: Any,
        message: WebSocketMessage,
    ) -> None:
        """Broadcast message to specific group of users (or a room string)."""
        if isinstance(user_ids, str):
            target_ids = [uid for uid in self.active_connections if uid in user_ids]
            for user_id in target_ids:
                await self.send_personal(user_id, message)
            return

        for user_id in user_ids:
            await self.send_personal(user_id, message)

    def register_handler(self, message_type: str, handler: Callable) -> None:
        """Register message handler."""
        self.handlers[message_type] = handler
        logger.info(f"Registered handler for message type: {message_type}")

    async def handle_message(self, user_id: str, message: WebSocketMessage) -> None:
        """Route message to appropriate handler."""
        handler = self.handlers.get(message.type or "")
        if handler:
            try:
                result = handler(user_id, message)
                if inspect.isawaitable(result):
                    await result
            except Exception as e:
                logger.error(f"Error handling message {message.type}: {str(e)}")
                error_msg = WebSocketMessage(
                    type=MessageType.ERROR.value,
                    data={"error": str(e)},
                    timestamp=datetime.utcnow(),
                )
                await self.send_personal(user_id, error_msg)
        else:
            logger.warning(f"No handler for message type: {message.type}")

    def get_connection_count(self, user_id: Optional[str] = None) -> int:
        """Get connection count."""
        if user_id:
            return len(self.active_connections.get(user_id, set()))
        return sum(len(conns) for conns in self.active_connections.values())

    def get_active_users(self) -> Set[str]:
        """Get set of active user IDs."""
        return set(self.active_connections.keys())


# ============================================================================
# EVENT BROADCASTER
# ============================================================================

class EventBroadcaster:
    """Broadcasts real-time events to connected clients."""

    def __init__(self, connection_manager: ConnectionManager):
        self.manager = connection_manager

    async def broadcast_resource_update(
        self,
        resource_id: str,
        resource_type: str,
        status: str,
        metrics: Optional[Dict[str, Any]] = None,
        user_ids: Optional[Set[str]] = None,
        user_id: Optional[str] = None,
        region: str = "us-east-1",
    ) -> None:
        """Broadcast resource update."""
        update = ResourceUpdate(
            resource_id=resource_id,
            resource_type=resource_type,
            status=status,
            region=region,
            metrics=metrics or {},
            timestamp=datetime.utcnow(),
        )
        message = WebSocketMessage(
            type=MessageType.RESOURCE_UPDATE.value,
            data=asdict(update),
            user_id=user_id,
            timestamp=datetime.utcnow(),
        )
        if user_id:
            await self.manager.send_personal(user_id, message)
        elif user_ids:
            await self.manager.broadcast_to_group(user_ids, message)
        else:
            await self.manager.broadcast(message)

    async def broadcast_cost_update(
        self,
        account_id: str,
        service: str = "Total",
        cost_usd: float = 0.0,
        trend_percent: float = 0.0,
        user_ids: Optional[Set[str]] = None,
        user_id: Optional[str] = None,
        current_cost: float = 0.0,
        previous_cost: float = 0.0,
        trend: str = "stable",
    ) -> None:
        """Broadcast cost update."""
        update = CostUpdate(
            account_id=account_id,
            service=service,
            cost_usd=cost_usd or current_cost,
            trend_percent=trend_percent,
            current_cost=current_cost or cost_usd,
            previous_cost=previous_cost,
            trend=trend,
            timestamp=datetime.utcnow(),
        )
        message = WebSocketMessage(
            type=MessageType.COST_UPDATE.value,
            data=asdict(update),
            user_id=user_id,
            timestamp=datetime.utcnow(),
        )
        if user_id:
            await self.manager.send_personal(user_id, message)
        elif user_ids:
            await self.manager.broadcast_to_group(user_ids, message)
        else:
            await self.manager.broadcast(message)

    async def broadcast_anomaly_alert(
        self,
        anomaly_id: str,
        anomaly_type: str,
        severity: str,
        description: str,
        resource_id: str = "",
        title: str = "",
        user_ids: Optional[Set[str]] = None,
        user_id: Optional[str] = None,
    ) -> None:
        """Broadcast anomaly detection alert."""
        alert = AnomalyAlert(
            anomaly_id=anomaly_id,
            resource_id=resource_id,
            anomaly_type=anomaly_type,
            severity=severity,
            title=title or anomaly_type,
            description=description,
            timestamp=datetime.utcnow(),
        )
        message = WebSocketMessage(
            type=MessageType.ANOMALY_ALERT.value,
            data=asdict(alert),
            user_id=user_id,
            timestamp=datetime.utcnow(),
        )
        if user_id:
            await self.manager.send_personal(user_id, message)
        elif user_ids:
            await self.manager.broadcast_to_group(user_ids, message)
        else:
            await self.manager.broadcast(message)

    async def broadcast_security_alert(
        self,
        finding_id: str,
        severity: str,
        title: str,
        description: str,
        resource_id: str = "",
        user_ids: Optional[Set[str]] = None,
        user_id: Optional[str] = None,
    ) -> None:
        """Broadcast security finding alert."""
        alert = SecurityAlert(
            finding_id=finding_id,
            resource_id=resource_id,
            title=title,
            severity=severity,
            description=description,
            timestamp=datetime.utcnow(),
        )
        message = WebSocketMessage(
            type=MessageType.SECURITY_ALERT.value,
            data=asdict(alert),
            user_id=user_id,
            timestamp=datetime.utcnow(),
        )
        if user_id:
            await self.manager.send_personal(user_id, message)
        elif user_ids:
            await self.manager.broadcast_to_group(user_ids, message)
        else:
            await self.manager.broadcast(message)

    async def send_activity_log(
        self,
        user_id: str,
        action: str,
        resource_type: str,
        resource_id: str,
        details: Dict[str, Any],
    ) -> None:
        """Send activity log entry."""
        message = WebSocketMessage(
            type=MessageType.ACTIVITY_LOG.value,
            data={
                "action": action,
                "resource_type": resource_type,
                "resource_id": resource_id,
                "details": details,
            },
            user_id=user_id,
            timestamp=datetime.utcnow(),
        )
        await self.manager.send_personal(user_id, message)

    async def send_ai_message(
        self,
        user_id: str,
        conversation_id: str,
        role: str,
        content: str,
        tokens_used: int = 0,
        cost_usd: float = 0.0,
    ) -> None:
        """Send AI message update."""
        message = WebSocketMessage(
            type=MessageType.AI_MESSAGE.value,
            data={
                "conversation_id": conversation_id,
                "role": role,
                "content": content,
                "tokens_used": tokens_used,
                "cost_usd": cost_usd,
            },
            user_id=user_id,
            timestamp=datetime.utcnow(),
        )
        await self.manager.send_personal(user_id, message)


# ============================================================================
# SINGLETON INSTANCES
# ============================================================================

_connection_manager: Optional[ConnectionManager] = None
_event_broadcaster: Optional[EventBroadcaster] = None


def get_connection_manager() -> ConnectionManager:
    """Get or create connection manager singleton."""
    global _connection_manager
    if _connection_manager is None:
        _connection_manager = ConnectionManager()
    return _connection_manager


def get_event_broadcaster() -> EventBroadcaster:
    """Get or create event broadcaster singleton."""
    global _event_broadcaster
    if _event_broadcaster is None:
        _event_broadcaster = EventBroadcaster(get_connection_manager())
    return _event_broadcaster
