import React, { useState, useEffect } from 'react';
import { useTheme } from '@mui/material/styles';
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
  TableBody
} from '@mui/material';
import {
  PictureAsPdf,
  TableChart,
  Description,
  Description as DescriptionIcon,
  Download as DownloadIcon,
  Refresh as RefreshIcon,
  GetApp as GetAppIcon,
  Settings as SettingsIcon,
  Add as AddIcon,
  Visibility as VisibilityIcon,
  Delete as DeleteIcon,
  CheckCircle,
  Assessment as AssessmentIcon
} from '@mui/icons-material';

interface ComplianceReportProps {
  analysisId?: string;
  documentId?: string;
  userId?: string;
  onReportGenerated?: (report: any) => void;
}

interface ComplianceReport {
  id: string;
  analysis_id: string;
  report_type: string;
  report_data: any;
  file_path: string;
  file_size: number;
  mime_type: string;
  created_at: string;
}

interface ReportTemplate {
  id: string;
  name: string;
  description: string;
  format: 'pdf' | 'excel' | 'word' | 'html';
  sections: string[];
  is_default: boolean;
}

const ComplianceReport: React.FC<ComplianceReportProps> = ({
  analysisId,
  documentId,
  userId = 'test-user-id',
  onReportGenerated,
}) => {
  const theme = useTheme();
  const [loading, setLoading] = useState(false);
  const [reports, setReports] = useState<ComplianceReport[]>([]);
  const [templates, setTemplates] = useState<ReportTemplate[]>([]);
  const [selectedTemplate, setSelectedTemplate] = useState<ReportTemplate | null>(null);
  const [showGenerateDialog, setShowGenerateDialog] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [reportFormat, setReportFormat] = useState<'pdf' | 'excel' | 'word' | 'html'>('pdf');

  // 获取报告模板
  const fetchReportTemplates = async () => {
    try {
      // 模拟报告模板数据
      const mockTemplates: ReportTemplate[] = [
        {
          id: '1',
          name: '标准合规报告',
          description: '包含基本合规分析结果的报告',
          format: 'pdf',
          sections: ['overview', 'violations', 'recommendations'],
          is_default: true,
        },
        {
          id: '2',
          name: '详细风险评估报告',
          description: '包含详细风险评估和建议的报告',
          format: 'pdf',
          sections: ['overview', 'risk_assessment', 'violations', 'recommendations', 'sensitive_data'],
          is_default: false,
        },
        {
          id: '3',
          name: 'Excel数据表',
          description: '以Excel格式导出的数据表',
          format: 'excel',
          sections: ['data_export'],
          is_default: false,
        },
        {
          id: '4',
          name: 'Word文档报告',
          description: '以Word格式导出的详细报告',
          format: 'word',
          sections: ['overview', 'violations', 'recommendations', 'appendix'],
          is_default: false,
        },
      ];
      setTemplates(mockTemplates);
    } catch (err) {
      console.error('获取报告模板失败:', err);
    }
  };

  // 获取已生成的报告
  const fetchReports = async () => {
    try {
      const response = await fetch(`/api/v1/compliance/reports?analysis_id=${analysisId}`);
      if (response.ok) {
        const data = await response.json();
        setReports(data.reports || []);
      }
    } catch (err) {
      console.error('获取报告失败:', err);
    }
  };

  // 生成报告
  const generateReport = async (template: ReportTemplate) => {
    if (!analysisId) {
      setError('请先选择分析结果');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const response = await fetch('/api/v1/compliance/reports', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('token')}`,
        },
        body: JSON.stringify({
          analysis_id: analysisId,
          report_type: template.format,
          template_id: template.id,
          sections: template.sections,
        }),
      });

      if (response.ok) {
        const result = await response.json();
        setReports(prev => [result.report, ...prev]);
        onReportGenerated?.(result);
        setShowGenerateDialog(false);
      } else {
        const errorData = await response.json();
        setError(errorData.detail || '生成报告失败');
      }
    } catch (err) {
      setError('网络错误，请稍后重试');
      console.error('生成报告失败:', err);
    } finally {
      setLoading(false);
    }
  };

  // 下载报告
  const downloadReport = async (report: ComplianceReport) => {
    try {
      const response = await fetch(`/api/v1/compliance/reports/${report.id}/download`);
      if (response.ok) {
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `compliance_report_${report.id}.${report.report_type}`;
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(url);
        document.body.removeChild(a);
      }
    } catch (err) {
      console.error('下载报告失败:', err);
    }
  };

  // 删除报告
  const deleteReport = async (reportId: string) => {
    try {
      const response = await fetch(`/api/v1/compliance/reports/${reportId}`, {
        method: 'DELETE',
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('token')}`,
        },
      });

      if (response.ok) {
        setReports(prev => prev.filter(r => r.id !== reportId));
      }
    } catch (err) {
      console.error('删除报告失败:', err);
    }
  };

  useEffect(() => {
    fetchReportTemplates();
    if (analysisId) {
      fetchReports();
    }
  }, [analysisId]);

  const getFormatIcon = (format: string) => {
    switch (format) {
      case 'pdf':
        return <PictureAsPdf color="error" />;
      case 'excel':
        return <TableChart color="success" />;
      case 'word':
        return <Description color="primary" />;
      case 'html':
        return <Description color="info" />;
      default:
        return <DescriptionIcon />;
    }
  };

  const getFormatColor = (format: string) => {
    switch (format) {
      case 'pdf':
        return theme.palette.error.main;
      case 'excel':
        return theme.palette.success.main;
      case 'word':
        return theme.palette.primary.main;
      case 'html':
        return theme.palette.info.main;
      default:
        return theme.palette.grey[500];
    }
  };

  const formatFileSize = (bytes: number) => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  const renderReportTemplates = () => (
    <Box>
      <Typography variant="h6" gutterBottom>
        报告模板
      </Typography>
      <Grid container spacing={2}>
        {templates.map((template) => (
          <Grid item xs={12} md={6} lg={4} key={template.id}>
            <Card
              sx={{ cursor: 'pointer', '&:hover': { boxShadow: 3 } }}
              onClick={() => {
                setSelectedTemplate(template);
                setShowGenerateDialog(true);
              }}
            >
              <CardContent>
                <Box display="flex" alignItems="center" mb={1}>
                  {getFormatIcon(template.format)}
                  <Typography variant="h6" sx={{ ml: 1 }}>
                    {template.name}
                  </Typography>
                  {template.is_default && (
                    <Chip label="默认" size="small" color="primary" sx={{ ml: 1 }} />
                  )}
                </Box>
                <Typography variant="body2" color="textSecondary" mb={2}>
                  {template.description}
                </Typography>
                <Box display="flex" alignItems="center" justifyContent="space-between">
                  <Chip
                    label={template.format.toUpperCase()}
                    size="small"
                    style={{ backgroundColor: getFormatColor(template.format) }}
                  />
                  <Typography variant="caption" color="textSecondary">
                    {template.sections.length} 个部分
                  </Typography>
                </Box>
              </CardContent>
            </Card>
          </Grid>
        ))}
      </Grid>
    </Box>
  );

  const renderGeneratedReports = () => (
    <Box>
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={2}>
        <Typography variant="h6">
          已生成的报告 ({reports.length})
        </Typography>
        <Button
          variant="contained"
          startIcon={<AddIcon />}
          onClick={() => setShowGenerateDialog(true)}
          disabled={!analysisId}
        >
          生成新报告
        </Button>
      </Box>

      {reports.length > 0 ? (
        <TableContainer component={Paper}>
          <Table>
            <TableHead>
              <TableRow>
                <TableCell>报告类型</TableCell>
                <TableCell>格式</TableCell>
                <TableCell>文件大小</TableCell>
                <TableCell>创建时间</TableCell>
                <TableCell>操作</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {reports.map((report) => (
                <TableRow key={report.id}>
                  <TableCell>
                    <Box display="flex" alignItems="center">
                      {getFormatIcon(report.report_type)}
                      <Typography variant="body2" sx={{ ml: 1 }}>
                        {report.report_type.toUpperCase()} 报告
                      </Typography>
                    </Box>
                  </TableCell>
                  <TableCell>
                    <Chip
                      label={report.mime_type}
                      size="small"
                      style={{ backgroundColor: getFormatColor(report.report_type) }}
                    />
                  </TableCell>
                  <TableCell>
                    {formatFileSize(report.file_size)}
                  </TableCell>
                  <TableCell>
                    {new Date(report.created_at).toLocaleString()}
                  </TableCell>
                  <TableCell>
                    <Box display="flex" gap={1}>
                      <Tooltip title="下载">
                        <IconButton
                          size="small"
                          onClick={() => downloadReport(report)}
                        >
                          <DownloadIcon />
                        </IconButton>
                      </Tooltip>
                      <Tooltip title="预览">
                        <IconButton size="small">
                          <VisibilityIcon />
                        </IconButton>
                      </Tooltip>
                      <Tooltip title="删除">
                        <IconButton
                          size="small"
                          onClick={() => deleteReport(report.id)}
                        >
                          <DeleteIcon />
                        </IconButton>
                      </Tooltip>
                    </Box>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </TableContainer>
      ) : (
        <Box textAlign="center" py={4}>
          <Typography color="textSecondary">
            暂无生成的报告
          </Typography>
          <Button
            variant="outlined"
            startIcon={<AddIcon />}
            onClick={() => setShowGenerateDialog(true)}
            disabled={!analysisId}
            sx={{ mt: 2 }}
          >
            生成第一个报告
          </Button>
        </Box>
      )}
    </Box>
  );

  const renderGenerateDialog = () => (
    <Dialog
      open={showGenerateDialog}
      onClose={() => setShowGenerateDialog(false)}
      maxWidth="md"
      fullWidth
    >
      <DialogTitle>
        生成合规报告
      </DialogTitle>
      <DialogContent>
        <Box sx={{ pt: 2 }}>
          <FormControl fullWidth sx={{ mb: 3 }}>
            <InputLabel>选择模板</InputLabel>
            <Select
              value={selectedTemplate?.id || ''}
              onChange={(e) => {
                const template = templates.find(t => t.id === e.target.value);
                setSelectedTemplate(template || null);
                if (template) {
                  setReportFormat(template.format);
                }
              }}
            >
              {templates.map((template) => (
                <MenuItem key={template.id} value={template.id}>
                  <Box display="flex" alignItems="center">
                    {getFormatIcon(template.format)}
                    <Box sx={{ ml: 1 }}>
                      <Typography variant="body1">{template.name}</Typography>
                      <Typography variant="caption" color="textSecondary">
                        {template.description}
                      </Typography>
                    </Box>
                  </Box>
                </MenuItem>
              ))}
            </Select>
          </FormControl>

          {selectedTemplate && (
            <Box>
              <Typography variant="subtitle1" gutterBottom>
                报告内容
              </Typography>
              <List dense>
                {selectedTemplate.sections.map((section, index) => (
                  <ListItem key={index}>
                    <ListItemIcon>
                      <CheckCircle color="success" />
                    </ListItemIcon>
                    <ListItemText primary={section} />
                  </ListItem>
                ))}
              </List>
            </Box>
          )}
        </Box>
      </DialogContent>
      <DialogActions>
        <Button onClick={() => setShowGenerateDialog(false)}>
          取消
        </Button>
        <Button
          variant="contained"
          onClick={() => selectedTemplate && generateReport(selectedTemplate)}
          disabled={loading || !selectedTemplate}
          startIcon={loading ? <CircularProgress size={20} /> : <AssessmentIcon />}
        >
          {loading ? '生成中...' : '生成报告'}
        </Button>
      </DialogActions>
    </Dialog>
  );

  return (
    <Box sx={{ p: 3 }}>
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={3}>
        <Typography variant="h4" component="h1">
          合规报告
        </Typography>
        <Box>
          <Button
            variant="outlined"
            startIcon={<RefreshIcon />}
            onClick={fetchReports}
            sx={{ mr: 1 }}
          >
            刷新
          </Button>
        </Box>
      </Box>

      {error && (
        <Alert severity="error" sx={{ mb: 3 }}>
          {error}
        </Alert>
      )}

      <Grid container spacing={3}>
        <Grid item xs={12} md={6}>
          {renderReportTemplates()}
        </Grid>
        <Grid item xs={12} md={6}>
          {renderGeneratedReports()}
        </Grid>
      </Grid>

      {renderGenerateDialog()}
    </Box>
  );
};

export default ComplianceReport;
