"""
Individual analyzer implementations for different aspects of code analysis.
"""

from typing import Any


class BaseAnalyzer:
    """Base class for all analyzers."""

    def __init__(self, project_index: dict[str, Any]):
        """
        Initialize analyzer.

        Args:
            project_index: Output from programmatic analyzer
        """
        self.project_index = project_index

    def get_services(self) -> dict[str, Any]:
        """Get services from project index."""
        return self.project_index.get("services", {})

    def get_first_service(self) -> tuple[str, dict[str, Any]] | None:
        """
        Get first service from project index.

        Returns:
            Tuple of (service_name, service_data) or None if no services
        """
        services = self.get_services()
        if not services:
            return None
        return next(iter(services.items()))


class CodeRelationshipsAnalyzer(BaseAnalyzer):
    """Analyzes code relationships and dependencies."""

    def get_prompt(self) -> str:
        """生成分析提示词。"""
        service_data_tuple = self.get_first_service()
        if not service_data_tuple:
            raise ValueError("项目索引中未找到服务")

        service_name, service_data = service_data_tuple
        routes = service_data.get("api", {}).get("routes", [])
        models = service_data.get("database", {}).get("models", {})

        routes_str = "\n".join(
            [
                f"  - {r['methods']} {r['path']} (位于 {r['file']})"
                for r in routes[:10]  # 限制前 10 个
            ]
        )

        models_str = "\n".join([f"  - {name}" for name in list(models.keys())[:10]])

        return f"""分析此项目中的代码关系。

**已知 API 路由:**
{routes_str}

**已知数据库模型:**
{models_str}

对于最重要的 3 个 API 路由，追踪完整的执行路径：
1. 哪个 handler/controller 处理它？
2. 调用了哪些 services/functions？
3. 发生了哪些数据库操作？
4. 使用了哪些外部服务？

以 JSON 格式输出分析结果，结构如下：
{{
  "relationships": [
    {{
      "route": "/api/endpoint",
      "handler": "function_name",
      "calls": ["service1.method", "service2.method"],
      "database_operations": ["User.create", "Post.query"],
      "external_services": ["stripe", "sendgrid"]
    }}
  ],
  "circular_dependencies": [],
  "dead_code_found": [],
  "score": 85
}}

使用 Read、Grep 和 Glob 工具分析代码库。专注于实际代码，而非猜测。"""

    def get_default_result(self) -> dict[str, Any]:
        """Get default result structure."""
        return {"score": 0, "relationships": []}


class BusinessLogicAnalyzer(BaseAnalyzer):
    """Analyzes business logic and workflows."""

    def get_prompt(self) -> str:
        """生成分析提示词。"""
        return """分析此项目中的业务逻辑。

识别关键的业务工作流（支付处理、用户注册、数据同步等）。
对于每个工作流：
1. 什么触发了它？（API 调用、后台任务、事件）
2. 主要步骤是什么？
3. 应用了哪些验证/业务规则？
4. 成功和失败时分别发生什么？

输出 JSON：
{
  "workflows": [
    {
      "name": "用户注册",
      "trigger": "POST /users",
      "steps": ["验证输入", "创建用户", "发送邮件", "返回令牌"],
      "business_rules": ["邮箱必须唯一", "密码至少 8 个字符"],
      "error_handling": "失败时回滚事务"
    }
  ],
  "key_business_rules": [],
  "score": 80
}

使用 Read 和 Grep 分析实际代码逻辑。"""

    def get_default_result(self) -> dict[str, Any]:
        """Get default result structure."""
        return {"score": 0, "workflows": []}


class ArchitectureAnalyzer(BaseAnalyzer):
    """Analyzes architecture patterns and design."""

    def get_prompt(self) -> str:
        """生成分析提示词。"""
        return """分析此代码库中使用的架构模式。

识别：
1. 设计模式（Repository、Factory、Dependency Injection 等）
2. 架构风格（MVC、分层架构、微服务等）
3. SOLID 原则遵循程度
4. 代码组织和关注点分离

输出 JSON：
{
  "architecture_style": "采用 MVC 模式的分层架构",
  "design_patterns": ["数据访问的 Repository 模式", "服务创建的 Factory 模式"],
  "solid_compliance": {
    "single_responsibility": 8,
    "open_closed": 7,
    "liskov_substitution": 6,
    "interface_segregation": 7,
    "dependency_inversion": 8
  },
  "suggestions": ["将验证逻辑提取到独立的验证器中"],
  "score": 75
}

使用 Read、Grep 和 Glob 分析实际代码结构。"""

    def get_default_result(self) -> dict[str, Any]:
        """Get default result structure."""
        return {"score": 0, "architecture_style": "unknown"}


class SecurityAnalyzer(BaseAnalyzer):
    """Analyzes security vulnerabilities."""

    def get_prompt(self) -> str:
        """生成分析提示词。"""
        return """对此代码库进行安全分析。

检查 OWASP Top 10 漏洞：
1. SQL 注入（使用原生查询、字符串拼接）
2. XSS（不安全的 HTML 渲染、缺少消毒处理）
3. 认证/授权问题
4. 敏感数据泄露（硬编码密钥、日志记录密码）
5. 安全配置错误
6. 不安全的依赖项（检查已知漏洞包）

输出 JSON：
{
  "vulnerabilities": [
    {
      "type": "SQL 注入",
      "severity": "high",
      "location": "users.py:45",
      "description": "使用用户输入的原始 SQL 查询",
      "recommendation": "使用参数化查询"
    }
  ],
  "security_score": 65,
  "critical_count": 2,
  "high_count": 5,
  "score": 65
}

使用 Grep 搜索安全反模式。"""

    def get_default_result(self) -> dict[str, Any]:
        """Get default result structure."""
        return {"score": 0, "vulnerabilities": []}


class PerformanceAnalyzer(BaseAnalyzer):
    """Analyzes performance bottlenecks."""

    def get_prompt(self) -> str:
        """生成分析提示词。"""
        return """分析此代码库中潜在的性能瓶颈。

查找：
1. N+1 查询问题（循环中的数据库查询）
2. 缺失的数据库索引
3. 低效算法（嵌套循环、重复计算）
4. 内存泄漏（未关闭的资源、大数据结构）
5. 异步上下文中的阻塞 I/O

输出 JSON：
{
  "bottlenecks": [
    {
      "type": "N+1 查询",
      "severity": "high",
      "location": "posts.py:120",
      "description": "在循环中为每篇文章加载评论",
      "impact": "数据库负载随文章数量线性增长",
      "fix": "使用预加载或联表查询"
    }
  ],
  "performance_score": 70,
  "score": 70
}

使用 Grep 查找数据库查询和循环。"""

    def get_default_result(self) -> dict[str, Any]:
        """Get default result structure."""
        return {"score": 0, "bottlenecks": []}


class CodeQualityAnalyzer(BaseAnalyzer):
    """Analyzes code quality and maintainability."""

    def get_prompt(self) -> str:
        """生成分析提示词。"""
        return """分析代码质量和可维护性。

检查：
1. 代码重复（重复的逻辑）
2. 函数复杂度（长函数、深层嵌套）
3. 代码异味（上帝类、特性依恋、散弹式修改）
4. 测试覆盖缺口
5. 文档质量

输出 JSON：
{
  "code_smells": [
    {
      "type": "函数过长",
      "location": "handlers.py:process_request",
      "lines": 250,
      "recommendation": "拆分为更小的函数"
    }
  ],
  "duplication_percentage": 15,
  "avg_function_complexity": 12,
  "documentation_score": 60,
  "maintainability_score": 70,
  "score": 70
}

使用 Read 和 Glob 分析代码结构。"""

    def get_default_result(self) -> dict[str, Any]:
        """Get default result structure."""
        return {"score": 0, "code_smells": []}


class AnalyzerFactory:
    """Factory for creating analyzer instances."""

    ANALYZER_CLASSES = {
        "code_relationships": CodeRelationshipsAnalyzer,
        "business_logic": BusinessLogicAnalyzer,
        "architecture": ArchitectureAnalyzer,
        "security": SecurityAnalyzer,
        "performance": PerformanceAnalyzer,
        "code_quality": CodeQualityAnalyzer,
    }

    @classmethod
    def create(cls, analyzer_name: str, project_index: dict[str, Any]) -> BaseAnalyzer:
        """
        Create analyzer instance.

        Args:
            analyzer_name: Name of analyzer to create
            project_index: Project index data

        Returns:
            Analyzer instance

        Raises:
            ValueError: If analyzer name is unknown
        """
        analyzer_class = cls.ANALYZER_CLASSES.get(analyzer_name)
        if not analyzer_class:
            raise ValueError(f"Unknown analyzer: {analyzer_name}")

        return analyzer_class(project_index)
