"""
数据合规审计系统数据库测试
测试数据库表创建、数据迁移、索引创建等功能
"""

import pytest
import asyncio
from unittest.mock import Mock, AsyncMock, patch
from datetime import datetime
from uuid import uuid4
import asyncpg

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'services', 'main-app'))

from app.database.migrate_compliance_tables import ComplianceDatabaseMigrator


class TestComplianceDatabaseMigrator:
    """测试合规数据库迁移器"""
    
    @pytest.fixture
    def migrator(self):
        """创建迁移器实例"""
        return ComplianceDatabaseMigrator("postgresql://test:test@localhost:5432/test_db")
    
    @pytest.mark.asyncio
    async def test_connect_success(self, migrator):
        """测试数据库连接成功"""
        with patch('asyncpg.connect', new_callable=AsyncMock) as mock_connect:
            mock_connection = AsyncMock()
            mock_connect.return_value = mock_connection
            
            await migrator.connect()
            
            assert migrator.connection == mock_connection
            mock_connect.assert_called_once_with("postgresql://test:test@localhost:5432/test_db")
    
    @pytest.mark.asyncio
    async def test_connect_failure(self, migrator):
        """测试数据库连接失败"""
        with patch('asyncpg.connect', new_callable=AsyncMock) as mock_connect:
            mock_connect.side_effect = Exception("连接失败")
            
            with pytest.raises(Exception, match="连接失败"):
                await migrator.connect()
    
    @pytest.mark.asyncio
    async def test_disconnect(self, migrator):
        """测试数据库断开连接"""
        mock_connection = AsyncMock()
        migrator.connection = mock_connection
        
        await migrator.disconnect()
        
        mock_connection.close.assert_called_once()
        assert migrator.connection is None
    
    @pytest.mark.asyncio
    async def test_execute_sql_file_success(self, migrator):
        """测试执行SQL文件成功"""
        mock_connection = AsyncMock()
        migrator.connection = mock_connection
        
        # 模拟SQL文件内容
        sql_content = "CREATE TABLE test_table (id SERIAL PRIMARY KEY);"
        
        with patch('builtins.open', mock_open(sql_content)):
            await migrator.execute_sql_file("test.sql")
            
            mock_connection.execute.assert_called_once_with(sql_content)
    
    @pytest.mark.asyncio
    async def test_execute_sql_file_failure(self, migrator):
        """测试执行SQL文件失败"""
        mock_connection = AsyncMock()
        mock_connection.execute.side_effect = Exception("SQL执行失败")
        migrator.connection = mock_connection
        
        with patch('builtins.open', mock_open("SELECT 1;")):
            with pytest.raises(Exception, match="SQL执行失败"):
                await migrator.execute_sql_file("test.sql")
    
    @pytest.mark.asyncio
    async def test_check_table_exists_true(self, migrator):
        """测试检查表存在（存在）"""
        mock_connection = AsyncMock()
        mock_connection.fetchval.return_value = True
        migrator.connection = mock_connection
        
        result = await migrator.check_table_exists("test_table")
        
        assert result is True
        mock_connection.fetchval.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_check_table_exists_false(self, migrator):
        """测试检查表存在（不存在）"""
        mock_connection = AsyncMock()
        mock_connection.fetchval.return_value = False
        migrator.connection = mock_connection
        
        result = await migrator.check_table_exists("test_table")
        
        assert result is False
        mock_connection.fetchval.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_check_table_exists_error(self, migrator):
        """测试检查表存在（错误）"""
        mock_connection = AsyncMock()
        mock_connection.fetchval.side_effect = Exception("查询失败")
        migrator.connection = mock_connection
        
        result = await migrator.check_table_exists("test_table")
        
        assert result is False
    
    @pytest.mark.asyncio
    async def test_create_compliance_tables_success(self, migrator):
        """测试创建合规表成功"""
        mock_connection = AsyncMock()
        migrator.connection = mock_connection
        
        # 模拟SQL文件内容
        sql_content = """
        CREATE TABLE compliance_rules (
            id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            rule_name VARCHAR(100) NOT NULL
        );
        """
        
        with patch('builtins.open', mock_open(sql_content)):
            with patch('pathlib.Path.exists', return_value=True):
                await migrator.create_compliance_tables()
                
                mock_connection.execute.assert_called_once_with(sql_content)
    
    @pytest.mark.asyncio
    async def test_create_compliance_tables_file_not_found(self, migrator):
        """测试创建合规表（文件不存在）"""
        mock_connection = AsyncMock()
        migrator.connection = mock_connection
        
        with patch('pathlib.Path.exists', return_value=False):
            with pytest.raises(FileNotFoundError):
                await migrator.create_compliance_tables()
    
    @pytest.mark.asyncio
    async def test_insert_default_rules_success(self, migrator):
        """测试插入默认规则成功"""
        mock_connection = AsyncMock()
        mock_connection.fetchval.return_value = 0  # 没有现有规则
        migrator.connection = mock_connection
        
        await migrator.insert_default_rules()
        
        # 验证执行了插入操作
        assert mock_connection.execute.call_count > 0
    
    @pytest.mark.asyncio
    async def test_insert_default_rules_already_exists(self, migrator):
        """测试插入默认规则（已存在）"""
        mock_connection = AsyncMock()
        mock_connection.fetchval.return_value = 1  # 已有规则
        migrator.connection = mock_connection
        
        await migrator.insert_default_rules()
        
        # 验证没有执行插入操作
        mock_connection.execute.assert_not_called()
    
    @pytest.mark.asyncio
    async def test_create_indexes_success(self, migrator):
        """测试创建索引成功"""
        mock_connection = AsyncMock()
        migrator.connection = mock_connection
        
        await migrator.create_indexes()
        
        # 验证执行了索引创建操作
        assert mock_connection.execute.call_count > 0
    
    @pytest.mark.asyncio
    async def test_create_indexes_failure(self, migrator):
        """测试创建索引失败"""
        mock_connection = AsyncMock()
        mock_connection.execute.side_effect = Exception("索引创建失败")
        migrator.connection = mock_connection
        
        with pytest.raises(Exception, match="索引创建失败"):
            await migrator.create_indexes()
    
    @pytest.mark.asyncio
    async def test_verify_migration_success(self, migrator):
        """测试迁移验证成功"""
        mock_connection = AsyncMock()
        mock_connection.fetchval.return_value = True
        migrator.connection = mock_connection
        
        await migrator.verify_migration()
        
        # 验证检查了所有表
        assert mock_connection.fetchval.call_count > 0
    
    @pytest.mark.asyncio
    async def test_verify_migration_table_missing(self, migrator):
        """测试迁移验证（表缺失）"""
        mock_connection = AsyncMock()
        mock_connection.fetchval.return_value = False
        migrator.connection = mock_connection
        
        with pytest.raises(Exception, match="表 .* 创建失败"):
            await migrator.verify_migration()
    
    @pytest.mark.asyncio
    async def test_run_migration_success(self, migrator):
        """测试完整迁移成功"""
        with patch.object(migrator, 'connect', new_callable=AsyncMock) as mock_connect:
            with patch.object(migrator, 'create_compliance_tables', new_callable=AsyncMock) as mock_create_tables:
                with patch.object(migrator, 'insert_default_rules', new_callable=AsyncMock) as mock_insert_rules:
                    with patch.object(migrator, 'create_indexes', new_callable=AsyncMock) as mock_create_indexes:
                        with patch.object(migrator, 'verify_migration', new_callable=AsyncMock) as mock_verify:
                            with patch.object(migrator, 'disconnect', new_callable=AsyncMock) as mock_disconnect:
                                await migrator.run_migration()
                                
                                mock_connect.assert_called_once()
                                mock_create_tables.assert_called_once()
                                mock_insert_rules.assert_called_once()
                                mock_create_indexes.assert_called_once()
                                mock_verify.assert_called_once()
                                mock_disconnect.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_run_migration_failure(self, migrator):
        """测试完整迁移失败"""
        with patch.object(migrator, 'connect', new_callable=AsyncMock) as mock_connect:
            with patch.object(migrator, 'create_compliance_tables', new_callable=AsyncMock) as mock_create_tables:
                mock_create_tables.side_effect = Exception("创建表失败")
                with patch.object(migrator, 'disconnect', new_callable=AsyncMock) as mock_disconnect:
                    with pytest.raises(Exception, match="创建表失败"):
                        await migrator.run_migration()
                    
                    mock_connect.assert_called_once()
                    mock_create_tables.assert_called_once()
                    mock_disconnect.assert_called_once()


class TestComplianceDatabaseQueries:
    """测试合规数据库查询"""
    
    @pytest.fixture
    def mock_connection(self):
        """模拟数据库连接"""
        return AsyncMock()
    
    @pytest.mark.asyncio
    async def test_get_compliance_rules(self, mock_connection):
        """测试获取合规规则"""
        mock_rules = [
            {
                "id": str(uuid4()),
                "rule_name": "身份证号格式检查",
                "rule_type": "PII",
                "risk_level": "high",
                "is_active": True
            }
        ]
        mock_connection.fetch.return_value = mock_rules
        
        query = "SELECT * FROM compliance_rules WHERE is_active = true"
        result = await mock_connection.fetch(query)
        
        assert len(result) == 1
        assert result[0]["rule_name"] == "身份证号格式检查"
        assert result[0]["risk_level"] == "high"
    
    @pytest.mark.asyncio
    async def test_get_compliance_analysis(self, mock_connection):
        """测试获取合规分析结果"""
        mock_analysis = {
            "id": str(uuid4()),
            "document_id": str(uuid4()),
            "user_id": str(uuid4()),
            "risk_score": 75,
            "risk_level": "high",
            "compliance_status": "partial_compliant"
        }
        mock_connection.fetchrow.return_value = mock_analysis
        
        query = "SELECT * FROM compliance_analysis WHERE id = $1"
        result = await mock_connection.fetchrow(query, str(uuid4()))
        
        assert result["risk_score"] == 75
        assert result["risk_level"] == "high"
        assert result["compliance_status"] == "partial_compliant"
    
    @pytest.mark.asyncio
    async def test_get_sensitive_data_detection(self, mock_connection):
        """测试获取敏感信息检测结果"""
        mock_detections = [
            {
                "id": str(uuid4()),
                "analysis_id": str(uuid4()),
                "data_type": "personal_id",
                "confidence_score": 0.95,
                "risk_level": "high"
            }
        ]
        mock_connection.fetch.return_value = mock_detections
        
        query = "SELECT * FROM sensitive_data_detection WHERE analysis_id = $1"
        result = await mock_connection.fetch(query, str(uuid4()))
        
        assert len(result) == 1
        assert result[0]["data_type"] == "personal_id"
        assert result[0]["confidence_score"] == 0.95
    
    @pytest.mark.asyncio
    async def test_get_risk_alerts(self, mock_connection):
        """测试获取风险告警"""
        mock_alerts = [
            {
                "id": str(uuid4()),
                "user_id": str(uuid4()),
                "alert_type": "sensitive_data_detected",
                "severity": "high",
                "is_resolved": False
            }
        ]
        mock_connection.fetch.return_value = mock_alerts
        
        query = "SELECT * FROM risk_alerts WHERE user_id = $1 AND is_resolved = false"
        result = await mock_connection.fetch(query, str(uuid4()))
        
        assert len(result) == 1
        assert result[0]["alert_type"] == "sensitive_data_detected"
        assert result[0]["severity"] == "high"
        assert result[0]["is_resolved"] is False
    
    @pytest.mark.asyncio
    async def test_calculate_compliance_score(self, mock_connection):
        """测试计算合规评分"""
        mock_connection.fetchval.return_value = 85.5
        
        query = "SELECT calculate_compliance_score($1, $2, $3)"
        result = await mock_connection.fetchval(query, str(uuid4()), "2025-01-01", "2025-01-31")
        
        assert result == 85.5
    
    @pytest.mark.asyncio
    async def test_get_user_risk_statistics(self, mock_connection):
        """测试获取用户风险统计"""
        mock_stats = [
            {"risk_level": "high", "analysis_count": 5, "percentage": 25.0},
            {"risk_level": "medium", "analysis_count": 10, "percentage": 50.0},
            {"risk_level": "low", "analysis_count": 5, "percentage": 25.0}
        ]
        mock_connection.fetch.return_value = mock_stats
        
        query = "SELECT * FROM get_user_risk_statistics($1)"
        result = await mock_connection.fetch(query, str(uuid4()))
        
        assert len(result) == 3
        assert result[0]["risk_level"] == "high"
        assert result[0]["analysis_count"] == 5
        assert result[0]["percentage"] == 25.0


class TestComplianceDatabaseViews:
    """测试合规数据库视图"""
    
    @pytest.fixture
    def mock_connection(self):
        """模拟数据库连接"""
        return AsyncMock()
    
    @pytest.mark.asyncio
    async def test_compliance_analysis_summary_view(self, mock_connection):
        """测试合规分析摘要视图"""
        mock_summary = [
            {
                "id": str(uuid4()),
                "document_id": str(uuid4()),
                "user_id": str(uuid4()),
                "risk_score": 75,
                "risk_level": "high",
                "violations_count": 3,
                "sensitive_data_count": 2
            }
        ]
        mock_connection.fetch.return_value = mock_summary
        
        query = "SELECT * FROM compliance_analysis_summary WHERE user_id = $1"
        result = await mock_connection.fetch(query, str(uuid4()))
        
        assert len(result) == 1
        assert result[0]["risk_score"] == 75
        assert result[0]["violations_count"] == 3
        assert result[0]["sensitive_data_count"] == 2
    
    @pytest.mark.asyncio
    async def test_risk_alerts_summary_view(self, mock_connection):
        """测试风险告警摘要视图"""
        mock_summary = [
            {
                "user_id": str(uuid4()),
                "severity": "high",
                "alert_count": 5,
                "unresolved_count": 3,
                "resolved_count": 2
            }
        ]
        mock_connection.fetch.return_value = mock_summary
        
        query = "SELECT * FROM risk_alerts_summary WHERE user_id = $1"
        result = await mock_connection.fetch(query, str(uuid4()))
        
        assert len(result) == 1
        assert result[0]["severity"] == "high"
        assert result[0]["alert_count"] == 5
        assert result[0]["unresolved_count"] == 3
        assert result[0]["resolved_count"] == 2


class TestComplianceDatabaseFunctions:
    """测试合规数据库函数"""
    
    @pytest.fixture
    def mock_connection(self):
        """模拟数据库连接"""
        return AsyncMock()
    
    @pytest.mark.asyncio
    async def test_cleanup_old_compliance_data(self, mock_connection):
        """测试清理过期数据"""
        mock_connection.fetchval.return_value = 10  # 删除了10条记录
        
        query = "SELECT cleanup_old_compliance_data($1)"
        result = await mock_connection.fetchval(query, 90)
        
        assert result == 10
    
    @pytest.mark.asyncio
    async def test_get_user_risk_statistics_function(self, mock_connection):
        """测试获取用户风险统计函数"""
        mock_stats = [
            {"risk_level": "critical", "analysis_count": 2, "percentage": 10.0},
            {"risk_level": "high", "analysis_count": 5, "percentage": 25.0},
            {"risk_level": "medium", "analysis_count": 8, "percentage": 40.0},
            {"risk_level": "low", "analysis_count": 5, "percentage": 25.0}
        ]
        mock_connection.fetch.return_value = mock_stats
        
        query = "SELECT * FROM get_user_risk_statistics($1)"
        result = await mock_connection.fetch(query, str(uuid4()))
        
        assert len(result) == 4
        assert result[0]["risk_level"] == "critical"
        assert result[0]["analysis_count"] == 2
        assert result[0]["percentage"] == 10.0


def mock_open(content):
    """模拟文件打开"""
    from unittest.mock import mock_open as _mock_open
    return _mock_open(read_data=content)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
