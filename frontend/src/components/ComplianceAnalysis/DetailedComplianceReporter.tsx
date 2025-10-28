import React, { useState } from 'react';
import {
  Warning,
  Info,
  CheckCircle,
  Description,
  Description as DescriptionIcon
} from '@mui/icons-material';
import {
  Box,
  Paper,
  Typography,
  Card,
  CardContent,
  Grid,
  Chip,
  Button,
  Divider,
  Alert,
  CircularProgress,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  IconButton,
  Tooltip,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  List,
  ListItem,
  ListItemText,
  ListItemIcon,
  Accordion,
  AccordionSummary,
  AccordionDetails,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  TextField,
  Switch,
  FormControlLabel,
  Slider,
  LinearProgress,
  Stepper,
  Step,
  StepLabel,
  StepContent,
} from '@mui/material';
import {
  ExpandMore as ExpandMoreIcon,
  Warning as WarningIcon,
  CheckCircle as CheckCircleIcon,
  Error as ErrorIcon,
  Info as InfoIcon,
  Assessment as AssessmentIcon,
  TrendingUp as TrendingUpIcon,
  TrendingDown as TrendingDownIcon,
  Security as SecurityIcon,
  Shield as ShieldIcon,
  Download as DownloadIcon,
  Share as ShareIcon,
  FilterList as FilterListIcon,
  Search as SearchIcon,
  Refresh as RefreshIcon,
  Settings as SettingsIcon,
} from '@mui/icons-material';
interface ViolationDetail {
  violation_id: string;
  standard: string;
  requirement: string;
  severity: string;
  description: string;
  legal_basis: string;
  sensitive_data: any;
  remediation: string;
  timeline: string;
  impact: string;
}

interface SensitiveDataItem {
  type: string;
  value: string;
  confidence: number;
  risk_level: string;
  context: string;
  applicable_standard: string;
  standard_name: string;
  protection_required: string;
}

interface AnalysisResult {
  analysis_id: string;
  sensitive_data_detection: SensitiveDataItem[];
  compliance_violations: ViolationDetail[];
  risk_assessment: {
    overall_risk_level: string;
    risk_score: number;
    risk_factors: string[];
    mitigation_priority: string;
  };
  detailed_report: any;
  improvement_plan: any;
  compliance_summary: string;
}

interface DetailedComplianceReporterProps {
  analysisResult: AnalysisResult | null;
}

const DetailedComplianceReporter: React.FC<DetailedComplianceReporterProps> = ({
  analysisResult
}) => {
  const [generatedReport, setGeneratedReport] = useState<string>('');
  const [loading, setLoading] = useState(false);

  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case 'critical': return '#f44336';
      case 'high': return '#ff5722';
      case 'medium': return '#ff9800';
      case 'low': return '#4caf50';
      default: return '#757575';
    }
  };

  const getSeverityIcon = (severity: string) => {
    switch (severity) {
      case 'critical': return <ErrorIcon color="error" />;
      case 'high': return <Warning color="warning" />;
      case 'medium': return <Info color="info" />;
      case 'low': return <CheckCircle color="success" />;
      default: return <InfoIcon />;
    }
  };

  const generateDetailedReport = () => {
    if (!analysisResult) return;

    setLoading(true);

    const report = `
# 数据合规审计详细报告

## 📋 报告概览

**分析时间**: ${new Date().toLocaleString('zh-CN')}
**分析ID**: ${analysisResult.analysis_id}
**合规评分**: ${analysisResult.risk_assessment.risk_score}/100
**风险等级**: ${analysisResult.risk_assessment.overall_risk_level.toUpperCase()}

---

## 🚨 违规详情分析

${analysisResult.compliance_violations.map((violation, index) => `
### 违规 ${index + 1}: ${violation.description}

**🔍 违规情况**:
${violation.description}

**⚖️ 适用法规**: ${violation.standard}
**📋 具体要求**: ${violation.requirement}
**⚠️ 严重程度**: ${violation.severity.toUpperCase()}

**📖 法律依据**:
${violation.legal_basis}

**💥 潜在影响**:
${violation.impact}

**🛠️ 改进建议**:
${violation.remediation}

**⏰ 实施时间**: ${violation.timeline}

---`).join('\n')}

## 🔍 敏感信息检测详情

${analysisResult.sensitive_data_detection.map((data, index) => `
### 敏感信息 ${index + 1}: ${data.type}

**🔍 检测内容**: ${data.value}
**⚠️ 风险等级**: ${data.risk_level.toUpperCase()}
**📊 置信度**: ${(data.confidence * 100).toFixed(1)}%
**📋 适用标准**: ${data.standard_name}
**🛡️ 保护要求**: ${data.protection_required}

---`).join('\n')}

## 📊 风险评估详情

**整体风险评分**: ${analysisResult.risk_assessment.risk_score}/100
**风险等级**: ${analysisResult.risk_assessment.overall_risk_level.toUpperCase()}

**主要风险因素**:
${analysisResult.risk_assessment.risk_factors.map(factor => `• ${factor}`).join('\n')}

**缓解优先级**: ${analysisResult.risk_assessment.mitigation_priority}

---

## 🛠️ 详细改进计划

### 🚨 紧急处理 (1-7天)
${analysisResult.improvement_plan?.immediate_actions?.actions?.map((action: any, index: number) => `
${index + 1}. ${action.action}`).join('\n') || '暂无紧急行动项'}

### 📈 短期改进 (1-3个月)
${analysisResult.improvement_plan?.short_term_improvements?.actions?.map((action: any, index: number) => `
${index + 1}. ${action.action}`).join('\n') || '暂无短期改进项'}

### 🎯 长期规划 (6-12个月)
${analysisResult.improvement_plan?.long_term_goals?.actions?.map((action: any, index: number) => `
${index + 1}. ${action.action}`).join('\n') || '暂无长期规划项'}

---

## 📋 合规建议总结

### 1. 数据安全保护
- 立即实施数据加密、访问控制、审计日志等安全措施
- 建立数据分类分级管理制度
- 定期进行安全漏洞扫描和修复

### 2. 合规机制建立
- 建立明确的同意收集机制（同意书、复选框等）
- 建立数据主体权利保护机制
- 制定数据保护政策和程序

### 3. 持续监控
- 建立持续的数据合规监控和评估机制
- 定期进行合规性审计
- 建立违规事件响应机制

### 4. 员工培训
- 定期进行数据保护法规培训
- 提高全员合规意识
- 建立合规考核机制

---

## 📞 联系信息

如需进一步咨询或技术支持，请联系合规团队。

**报告生成时间**: ${new Date().toLocaleString('zh-CN')}
**系统版本**: 数据合规审计系统 v1.0
`;

    setGeneratedReport(report);
    setLoading(false);
  };

  const downloadReport = () => {
    if (!generatedReport) return;

    const blob = new Blob([generatedReport], { type: 'text/plain;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `detailed_compliance_report_${new Date().toISOString().split('T')[0]}.txt`;
    link.click();
    URL.revokeObjectURL(url);
  };

  if (!analysisResult) {
    return (
      <Card>
        <CardContent>
          <Typography variant="h6" gutterBottom>
            详细合规报告生成器
          </Typography>
          <Alert severity="info">
            请先执行合规分析，然后生成详细报告
          </Alert>
        </CardContent>
      </Card>
    );
  }

  return (
    <Box>
      <Card sx={{ mb: 3 }}>
        <CardContent>
          <Box display="flex" alignItems="center" gap={2} mb={2}>
            <Description color="primary" />
            <Typography variant="h6">
              详细合规报告生成器
            </Typography>
          </Box>
          
          <Typography variant="body2" color="textSecondary" paragraph>
            生成详细的文字格式合规审计报告，包含：
            <br />• 违规详情和原因分析
            <br />• 敏感信息检测结果
            <br />• 风险评估和改进建议
            <br />• 分阶段的实施计划
          </Typography>

          <Box display="flex" gap={2} mb={2}>
            <Button
              variant="contained"
              onClick={generateDetailedReport}
              disabled={loading}
              startIcon={loading ? <CircularProgress size={20} /> : <DescriptionIcon />}
            >
              {loading ? '生成中...' : '生成详细报告'}
            </Button>
            
            {generatedReport && (
              <Button
                variant="outlined"
                startIcon={<DownloadIcon />}
                onClick={downloadReport}
              >
                下载报告
              </Button>
            )}
          </Box>
        </CardContent>
      </Card>

      {generatedReport && (
        <Card>
          <CardContent>
            <Typography variant="h6" gutterBottom>
              生成的详细合规报告
            </Typography>
            <Paper 
              sx={{ 
                p: 2, 
                maxHeight: '600px', 
                overflow: 'auto',
                backgroundColor: '#f5f5f5',
                fontFamily: 'monospace',
                fontSize: '14px',
                lineHeight: 1.6
              }}
            >
              <pre style={{ margin: 0, whiteSpace: 'pre-wrap' }}>
                {generatedReport}
              </pre>
            </Paper>
          </CardContent>
        </Card>
      )}
    </Box>
  );
};

export default DetailedComplianceReporter;
