from astrbot.api.event import filter, AstrMessageEvent, MessageEventResult, MessageChain
from astrbot.api.star import Context, Star, register
from astrbot.api.event import filter, AstrMessageEvent, MessageEventResult, MessageChain
from astrbot.api.star import Context, Star, register
from astrbot.api import logger, AstrBotConfig
from astrbot.api.event.filter import PlatformAdapterType
import asyncio
import datetime
import os

import astrbot.api.message_components as Comp

@register("astrbot_plugin_time_reporting", "FengYing1314", "整点报时插件", "1.1.0")
class MyPlugin(Star):
    def __init__(self, context: Context, config: AstrBotConfig):
        super().__init__(context)
        self.config = config
        self.task = None

    async def initialize(self):
        """Plugin initialization"""
        self.task = asyncio.create_task(self._scheduler_task())
        logger.info(f"Time reporting plugin initialized. Interval: {self.config.get('interval')}h, Groups: {self.config.get('target_groups')}")

    async def terminate(self):
        """Plugin termination"""
        if self.task:
            self.task.cancel()
            logger.info("Time reporting task stopped.")

    async def _scheduler_task(self):
        """Background task for scheduling reports"""
        while True:
            try:
                now = datetime.datetime.now()
                # Calculate seconds until next hour
                next_hour = (now + datetime.timedelta(hours=1)).replace(minute=0, second=0, microsecond=0)
                seconds_until_next_hour = (next_hour - now).total_seconds()
                
                # Sleep until next hour
                await asyncio.sleep(seconds_until_next_hour)
                
                # Wait a small buffer to ensure we are past the hour
                await asyncio.sleep(1)
                
                await self._send_time_report()
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error in time reporting scheduler: {e}")
                await asyncio.sleep(60) # Retry after 1 minute on error

    async def _send_time_report(self):
        """Send time report to configured groups"""
        now = datetime.datetime.now()
        hour = now.hour
        
        # Check interval
        interval = self.config.get("interval", 3)
        if hour % interval != 0:
            return

        # 1-12 mapping. 0->12, 1->1, 12->12, 13->1, 23->11
        image_index = hour % 12
        if image_index == 0:
            image_index = 12
            
        image_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "pic", f"{image_index}.gif"))
        
        if not os.path.exists(image_path):
            logger.error(f"Time reporting image not found: {image_path}")
            return

        # Send to all target groups
        target_groups = self.config.get("target_groups", [])
        for umo_str in target_groups:
            try:
                # Construct message chain
                chain = MessageChain()
                chain.chain = [
                    Comp.Plain(f"现在是 {hour} 点整！"),
                    Comp.Image.fromFileSystem(image_path)
                ]
                
                # Use context.send_message with the stored unified_msg_origin string
                await self.context.send_message(umo_str, chain)
                    
            except Exception as e:
                logger.error(f"Failed to send time report to {umo_str}: {e}")

    @filter.command("tr")
    async def tr_cmd(self, event: AstrMessageEvent, action: str = None, arg: str = None):
        '''整点报时指令
        /tr on - 开启当前群报时
        /tr off - 关闭当前群报时
        /tr interval [num] - 设置报时间隔(小时)
        /tr test [hour] - 测试报时
        '''
        if not action:
            yield event.plain_result("请输入指令: /tr on, /tr off, /tr interval [num], /tr test [hour]")
            return

        # Get unified message origin string
        umo_str = event.unified_msg_origin
        
        if not umo_str:
             yield event.plain_result("无法获取会话信息。")
             return
        
        # For display purposes, try to get a readable ID
        display_id = event.get_group_id() or event.get_session_id() or umo_str

        if action == "on":
            target_groups = self.config.get("target_groups", [])
            if umo_str not in target_groups:
                target_groups.append(umo_str)
                self.config["target_groups"] = target_groups
                self.config.save_config()
                yield event.plain_result(f"已开启本群({display_id})整点报时。")
            else:
                yield event.plain_result("本群已开启整点报时。")
        
        elif action == "off":
            target_groups = self.config.get("target_groups", [])
            if umo_str in target_groups:
                target_groups.remove(umo_str)
                self.config["target_groups"] = target_groups
                self.config.save_config()
                yield event.plain_result(f"已关闭本群({display_id})整点报时。")
            else:
                yield event.plain_result("本群未开启整点报时。")

        elif action == "interval":
            if not arg:
                yield event.plain_result("请输入有效的间隔小时数，例如: /tr interval 3")
                return
            
            try:
                val = int(arg)
            except (ValueError, TypeError):
                yield event.plain_result("请输入有效的间隔小时数，例如: /tr interval 3")
                return
            if val < 1:
                yield event.plain_result("间隔必须大于0。")
                return
                
            self.config["interval"] = val
            self.config.save_config()
            yield event.plain_result(f"已设置报时将在 {val} 的倍数小时进行 (如 {val}点, {val*2}点...)。")

        elif action == "test":
            try:
                test_hour = int(arg) if arg is not None else datetime.datetime.now().hour
            except (ValueError, TypeError):
                test_hour = datetime.datetime.now().hour
            
            image_index = test_hour % 12
            if image_index == 0: image_index = 12
            
            image_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "pic", f"{image_index}.gif"))
            logger.info(f"Testing time report. Hour: {test_hour}, Image: {image_path}")
            
            if not os.path.exists(image_path):
                logger.error(f"Image not found: {image_path}")
                yield event.plain_result(f"图片不存在: {image_path}")
                return
                
            chain = [
                Comp.Plain(f"测试报时 ({test_hour}点): "),
                Comp.Image.fromFileSystem(image_path)
            ]
            yield event.chain_result(chain)
