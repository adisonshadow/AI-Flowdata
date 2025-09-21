"""
简单插件示例

展示如何使用 Biezhi SDK 0.1 版本创建基本的插件。
"""

import asyncio
from biezhi import send_data, receive_data, log_message, info, error


async def simple_data_processor():
    """
    简单的数据处理插件示例
    
    功能：
    1. 接收输入数据
    2. 处理数据（简单的字符串转换）
    3. 发送处理结果
    4. 记录日志
    """
    
    try:
        # 记录插件启动
        await info("简单数据处理插件启动")
        
        # 接收输入数据
        await info("等待接收输入数据...")
        input_data = await receive_data()
        await info(f"接收到输入数据: {input_data}")
        
        # 处理数据
        processed_data = process_input(input_data)
        await info(f"数据处理完成: {processed_data}")
        
        # 发送处理结果
        await send_data(processed_data)
        await info("处理结果已发送")
        
        return processed_data
        
    except Exception as e:
        await error(f"插件执行出错: {str(e)}")
        raise


def process_input(data: dict) -> dict:
    """
    处理输入数据的简单逻辑
    
    Args:
        data: 输入数据字典
        
    Returns:
        处理后的数据字典
    """
    result = {}
    
    for key, value in data.items():
        if isinstance(value, str):
            # 字符串处理：转换为大写
            result[f"processed_{key}"] = value.upper()
        elif isinstance(value, (int, float)):
            # 数字处理：乘以2
            result[f"processed_{key}"] = value * 2
        elif isinstance(value, list):
            # 列表处理：反转顺序
            result[f"processed_{key}"] = value[::-1]
        else:
            # 其他类型：保持原样
            result[f"processed_{key}"] = value
    
    return result


async def main():
    """主函数"""
    try:
        result = await simple_data_processor()
        print(f"插件执行成功，结果: {result}")
    except Exception as e:
        print(f"插件执行失败: {e}")
        return 1
    return 0


if __name__ == "__main__":
    # 运行插件
    exit_code = asyncio.run(main())
    exit(exit_code)
