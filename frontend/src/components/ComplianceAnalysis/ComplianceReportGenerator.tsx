import React, { useState } from 'react';
import {
  Box,
  Typography,
  Card,
  CardContent,
  Grid,
  Chip,
  IconButton,
  Tooltip,
  LinearProgress,
  CircularProgress,
  Alert,
  Button,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  List,
  ListItem,
  ListItemText,
  ListItemIcon,
  Divider,
  Paper,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  TableContainer,
  Table,
  TableHead,
  TableRow,
  TableCell,
  TableBody,
  TextField,
  Switch,
  FormControlLabel,
  Slider
} from '@mui/material';
import {
  Error as ErrorIcon,
  Warning,
  Info as InfoIcon,
  CheckCircle,
  Download as DownloadIcon,
  Refresh as RefreshIcon,
  GetApp as GetAppIcon,
  Settings as SettingsIcon,
  Add as AddIcon,
  Delete as DeleteIcon,
  Visibility as VisibilityIcon,
  Description,
  Description as DescriptionIcon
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

interface ComplianceReportGeneratorProps {
  analysisResult: AnalysisResult | null;
  onGenerateReport?: (report: string) => void;
}

const ComplianceReportGenerator: React.FC<ComplianceReportGeneratorProps> = ({
  analysisResult,
  onGenerateReport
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
      case 'medium': return <InfoIcon color="info" />;
      case 'low': return <CheckCircle color="success" />;
      default: return <InfoIcon />;
    }
  };

  const generateTextReport = () => {
    if (!analysisResult) return;

    setLoading(true);

    const report = `
# 数据合规审计报告

## 📊 执行摘要

**合规评分**: ${analysisResult.risk_assessment.risk_score}/100
**风险等级**: ${analysisResult.risk_assessment.overall_risk_level}
**严重违规数量**: ${analysisResult.compliance_violations.filter(v => v.severity === 'critical').length} 项
**高风险信息**: ${analysisResult.sensitive_data_detection.filter(d => d.risk_level === 'high' || d.risk_level === 'critical').length} 项
**敏感信息总数**: ${analysisResult.sensitive_data_detection.length} 项

---

## 🚨 合规违规详情

${analysisResult.compliance_violations.map((violation, index) => `
### ${index + 1}. ${violation.description}

**违规等级**: ${violation.severity.toUpperCase()}
**适用标准**: ${violation.standard}
**具体要求**: ${violation.requirement}

**违规原因**:
${violation.legal_basis}

**潜在影响**:
${violation.impact}

**改进建议**:
${violation.remediation}

**实施时间表**: ${violation.timeline}

---`).join('\n')}

## 🔍 敏感信息检测结果

${analysisResult.sensitive_data_detection.map((data, index) => `
### ${index + 1}. ${data.type} - ${data.value}

**风险等级**: ${data.risk_level.toUpperCase()}
**置信度**: ${(data.confidence * 100).toFixed(1)}%
**适用标准**: ${data.standard_name}
**保护要求**: ${data.protection_required}

---`).join('\n')}

## 📈 风险评估

**整体风险评分**: ${analysisResult.risk_assessment.risk_score}/100
**风险等级**: ${analysisResult.risk_assessment.overall_risk_level}
**主要风险因素**:
${analysisResult.risk_assessment.risk_factors.map(factor => `- ${factor}`).join('\n')}

**缓解优先级**: ${analysisResult.risk_assessment.mitigation_priority}

---

## 🛠️ 改进计划

### 立即行动 (1-7天)
${analysisResult.improvement_plan?.immediate_actions?.actions?.map((action: any) => `- ${action.action}`).join('\n') || '暂无紧急行动项'}

### 短期目标 (1-3个月)
${analysisResult.improvement_plan?.short_term_improvements?.actions?.map((action: any) => `- ${action.action}`).join('\n') || '暂无短期改进项'}

### 长期规划 (6-12个月)
${analysisResult.improvement_plan?.long_term_goals?.actions?.map((action: any) => `- ${action.action}`).join('\n') || '暂无长期规划项'}

---

## 📋 合规建议总结

1. **数据安全保护**: 立即实施数据加密、访问控制、审计日志等安全措施
2. **合规机制建立**: 建立明确的同意收集机制和数据主体权利保护机制
3. **持续监控**: 建立持续的数据合规监控和评估机制
4. **员工培训**: 定期进行数据保护法规培训，提高全员合规意识

---

**报告生成时间**: ${new Date().toLocaleString('zh-CN')}
**分析ID**: ${analysisResult.analysis_id}
`;

    setGeneratedReport(report);
    onGenerateReport?.(report);
    setLoading(false);
  };

  const downloadReport = () => {
    if (!generatedReport) return;

    const blob = new Blob([generatedReport], { type: 'text/plain;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `compliance_report_${new Date().toISOString().split('T')[0]}.txt`;
    link.click();
    URL.revokeObjectURL(url);
  };

  if (!analysisResult) {
    return (
      <Card>
        <CardContent>
          <Typography variant="h6" gutterBottom>
            合规报告生成器
          </Typography>
          <Alert severity="info">
            请先执行合规分析，然后生成文字报告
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
              合规报告生成器
            </Typography>
          </Box>
          
          <Typography variant="body2" color="textSecondary" paragraph>
            生成详细的文字格式合规审计报告，包含违规详情、原因分析和改进建议
          </Typography>

          <Box display="flex" gap={2} mb={2}>
            <Button
              variant="contained"
              onClick={generateTextReport}
              disabled={loading}
              startIcon={loading ? <CircularProgress size={20} /> : <DescriptionIcon />}
            >
              {loading ? '生成中...' : '生成文字报告'}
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
              生成的合规报告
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

export default ComplianceReportGenerator;
