"""
客服工具集合
定义 Agent 可以使用的各种工具
"""
from typing import Annotated
from langchain_core.tools import tool

from src.knowledge_base import KnowledgeBase


# 全局知识库实例
_kb_instance = None


def get_knowledge_base() -> KnowledgeBase:
    """获取知识库实例（单例模式）"""
    global _kb_instance
    if _kb_instance is None:
        _kb_instance = KnowledgeBase()
    return _kb_instance


@tool
def search_knowledge_base(query: Annotated[str, "用户的问题或搜索查询"]) -> str:
    """
    搜索知识库以查找相关信息。
    当用户询问产品信息、使用方法、常见问题等时使用此工具。
    
    Args:
        query: 用户的问题或搜索查询
        
    Returns:
        从知识库中检索到的相关信息
    """
    kb = get_knowledge_base()
    results = kb.search(query, k=3)
    
    if not results:
        return "抱歉，我在知识库中没有找到相关信息。"
    
    # 格式化结果
    formatted_results = []
    for i, doc in enumerate(results, 1):
        content = doc.page_content.strip()
        formatted_results.append(f"[相关信息 {i}]\n{content}")
    
    return "\n\n".join(formatted_results)


@tool
def get_order_status(order_id: Annotated[str, "订单号"]) -> str:
    """
    查询订单状态。
    当用户询问订单信息、物流状态等时使用此工具。
    
    Args:
        order_id: 订单号
        
    Returns:
        订单状态信息
    """
    # 这是一个示例实现，实际应该连接到真实的订单系统
    # 这里返回模拟数据
    mock_orders = {
        "12345": {
            "status": "已发货",
            "tracking": "SF1234567890",
            "estimated_delivery": "2025-12-05"
        },
        "67890": {
            "status": "处理中",
            "tracking": "",
            "estimated_delivery": "2025-12-06"
        }
    }
    
    order = mock_orders.get(order_id)
    if order:
        if order["status"] == "已发货":
            return f"订单 {order_id} 状态：{order['status']}\n物流单号：{order['tracking']}\n预计送达：{order['estimated_delivery']}"
        else:
            return f"订单 {order_id} 状态：{order['status']}\n预计发货后送达：{order['estimated_delivery']}"
    else:
        return f"抱歉，未找到订单号 {order_id} 的信息。请确认订单号是否正确。"


@tool
def get_faq(category: Annotated[str, "FAQ 类别，如：退换货、支付、配送等"]) -> str:
    """
    获取常见问题解答。
    当用户询问常见问题时使用此工具。
    
    Args:
        category: FAQ 类别
        
    Returns:
        该类别的常见问题解答
    """
    # 示例 FAQ 数据
    faqs = {
        "退换货": """
【退换货政策】
1. 7天无理由退换货：商品签收后7天内，如无质量问题可申请退换货
2. 退货条件：商品及包装保持完好，不影响二次销售
3. 退款时间：退货商品验收通过后3-5个工作日原路退回
4. 换货流程：联系客服 → 提交申请 → 寄回商品 → 审核通过 → 发出新品
        """,
        "支付": """
【支付方式】
1. 支持支付宝、微信支付、银行卡支付
2. 支持花呗分期、信用卡分期
3. 企业客户支持对公转账
4. 支付安全：采用SSL加密，保障支付安全
        """,
        "配送": """
【配送说明】
1. 配送范围：全国大部分地区（偏远地区除外）
2. 配送时效：一般3-5个工作日送达
3. 运费政策：订单满99元免运费
4. 物流查询：可通过订单号查询物流信息
        """
    }
    
    result = faqs.get(category)
    if result:
        return result
    else:
        available_categories = "、".join(faqs.keys())
        return f"抱歉，没有找到 '{category}' 类别的FAQ。可用类别有：{available_categories}"


# 导出所有工具
ALL_TOOLS = [
    search_knowledge_base,
    get_order_status,
    get_faq
]
