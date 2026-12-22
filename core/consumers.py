from channels.generic.websocket import AsyncJsonWebsocketConsumer

class UpdatesConsumer(AsyncJsonWebsocketConsumer):
    group = "hms_updates"
    async def connect(self):
        if not self.scope["user"].is_authenticated:
            await self.close(); return
        await self.channel_layer.group_add(self.group, self.channel_name)
        await self.accept()
    async def disconnect(self, code):
        await self.channel_layer.group_discard(self.group, self.channel_name)
    async def hms_event(self, event):
        await self.send_json(event["payload"])
