import React, { useState, useEffect } from 'react';
import { format } from 'date-fns';
import { zhCN } from 'date-fns/locale';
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
  Slider,
  Tabs,
  Tab,
  FormGroup,
  Checkbox,
  Stepper,
  Step,
  StepLabel,
  StepContent
} from '@mui/material';
import {
  Check as CheckIcon,
  Warning as WarningIcon,
  Info as InfoIcon,
  Settings as SettingsIcon,
  Refresh as RefreshIcon,
  GetApp as GetAppIcon,
  Add as AddIcon,
  Delete as DeleteIcon,
  Visibility as VisibilityIcon,
  Edit as EditIcon,
  Save as SaveIcon,
  Cancel as CancelIcon,
  Download as DownloadIcon,
  Email as EmailIcon,
  Schedule as ScheduleIcon,
  CheckCircle as CheckCircleIcon,
  Error as ErrorIcon,
  Description as ReportIcon,
  Preview as PreviewIcon
} from '@mui/icons-material';

interface ReportConfig {
  id: string;
  name: string;
  description: string;
  reportType: 'compliance' | 'risk' | 'audit' | 'performance';
  format: 'pdf' | 'excel' | 'word';
  dateRange: {
    start: string;
    end: string;
  };
  filters: {
    departments: string[];
    riskLevels: string[];
    complianceTypes: string[];
  };
  sections: string[];
  includeCharts: boolean;
  includeRecommendations: boolean;
}

interface ReportTemplate {
  id: string;
  name: string;
  description: string;
  type: string;
  sections: string[];
  isDefault: boolean;
}

interface ReportGeneratorProps {
  onGenerate?: (config: ReportConfig) => void;
  onPreview?: (config: ReportConfig) => void;
  onSave?: (config: ReportConfig) => void;
}

const ReportGenerator: React.FC<ReportGeneratorProps> = ({
  onGenerate,
  onPreview,
  onSave,
}) => {
  const [activeStep, setActiveStep] = useState(0);
  const [config, setConfig] = useState<ReportConfig>({
    id: '',
    name: '',
    description: '',
    reportType: 'compliance',
    format: 'pdf',
    dateRange: {
      start: format(new Date(Date.now() - 30 * 24 * 60 * 60 * 1000), 'yyyy-MM-dd'),
      end: format(new Date(), 'yyyy-MM-dd'),
    },
    filters: {
      departments: [],
      riskLevels: [],
      complianceTypes: [],
    },
    sections: [],
    includeCharts: true,
    includeRecommendations: true,
  });

  const [templates, setTemplates] = useState<ReportTemplate[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [previewDialog, setPreviewDialog] = useState(false);
  const [savedConfigs, setSavedConfigs] = useState<ReportConfig[]>([]);

  // 预定义模板
  const defaultTemplates: ReportTemplate[] = [
    {
      id: 'compliance-summary',
      name: '合规性总结报告',
      description: '包含合规性评估、风险分析和改进建议',
      type: 'compliance',
      sections: ['executive-summary', 'compliance-status', 'risk-analysis', 'recommendations'],
      isDefault: true,
    },
    {
      id: 'risk-assessment',
      name: '风险评估报告',
      description: '详细的风险评估和缓解措施',
      type: 'risk',
      sections: ['risk-overview', 'risk-matrix', 'mitigation-plans', 'monitoring'],
      isDefault: true,
    },
    {
      id: 'audit-report',
      name: '审计报告',
      description: '审计发现、建议和行动计划',
      type: 'audit',
      sections: ['audit-scope', 'findings', 'recommendations', 'action-plan'],
      isDefault: true,
    },
  ];

  // 报告类型选项
  const reportTypes = [
    { value: 'compliance', label: '合规性报告', icon: <CheckIcon /> },
    { value: 'risk', label: '风险评估报告', icon: <WarningIcon /> },
    { value: 'audit', label: '审计报告', icon: <InfoIcon /> },
    { value: 'performance', label: '性能报告', icon: <SettingsIcon /> },
  ];

  // 报告格式选项
  const reportFormats = [
    { value: 'pdf', label: 'PDF', description: '适合打印和分享' },
    { value: 'excel', label: 'Excel', description: '适合数据分析' },
    { value: 'word', label: 'Word', description: '适合编辑和协作' },
  ];

  // 可选的报告章节
  const availableSections = [
    { id: 'executive-summary', name: '执行摘要', description: '报告要点总结' },
    { id: 'compliance-status', name: '合规状态', description: '当前合规性评估' },
    { id: 'risk-analysis', name: '风险分析', description: '风险识别和评估' },
    { id: 'recommendations', name: '改进建议', description: '优化建议和行动计划' },
    { id: 'detailed-findings', name: '详细发现', description: '具体问题和发现' },
    { id: 'action-plan', name: '行动计划', description: '实施计划和时间表' },
    { id: 'appendix', name: '附录', description: '支持材料和数据' },
  ];

  useEffect(() => {
    setTemplates(defaultTemplates);
    loadSavedConfigs();
  }, []);

  const loadSavedConfigs = () => {
    // 模拟加载已保存的配置
    const saved = localStorage.getItem('report-configs');
    if (saved) {
      setSavedConfigs(JSON.parse(saved));
    }
  };

  const handleNext = () => {
    setActiveStep((prevStep) => prevStep + 1);
  };

  const handleBack = () => {
    setActiveStep((prevStep) => prevStep - 1);
  };

  const handleConfigChange = (field: keyof ReportConfig, value: any) => {
    setConfig((prev) => ({
      ...prev,
      [field]: value,
    }));
  };

  const handleFilterChange = (filterType: keyof ReportConfig['filters'], value: string[]) => {
    setConfig((prev) => ({
      ...prev,
      filters: {
        ...prev.filters,
        [filterType]: value,
      },
    }));
  };

  const handleSectionToggle = (sectionId: string) => {
    setConfig((prev) => ({
      ...prev,
      sections: prev.sections.includes(sectionId)
        ? prev.sections.filter((id) => id !== sectionId)
        : [...prev.sections, sectionId],
    }));
  };

  const handleTemplateSelect = (template: ReportTemplate) => {
    setConfig((prev) => ({
      ...prev,
      name: template.name,
      description: template.description,
      reportType: template.type as any,
      sections: template.sections,
    }));
  };

  const handleGenerate = async () => {
    setLoading(true);
    setError(null);

    try {
      // 模拟报告生成
      await new Promise((resolve) => setTimeout(resolve, 2000));
      
      if (onGenerate) {
        onGenerate(config);
      }
      
      setLoading(false);
    } catch (err) {
      setError('报告生成失败，请重试');
      setLoading(false);
    }
  };

  const handlePreview = () => {
    if (onPreview) {
      onPreview(config);
    }
    setPreviewDialog(true);
  };

  const handleSave = () => {
    const newConfig = {
      ...config,
      id: Date.now().toString(),
    };
    
    const updatedConfigs = [...savedConfigs, newConfig];
    setSavedConfigs(updatedConfigs);
    localStorage.setItem('report-configs', JSON.stringify(updatedConfigs));
    
    if (onSave) {
      onSave(newConfig);
    }
  };

  const steps = [
    {
      label: '选择模板',
      content: (
        <Box>
          <Typography variant="h6" gutterBottom>
            选择报告模板
          </Typography>
          <Grid container spacing={2}>
            {templates.map((template) => (
              <Grid item xs={12} md={6} key={template.id}>
                <Card
                  sx={{
                    cursor: 'pointer',
                    border: config.sections.length > 0 && template.sections.every(s => config.sections.includes(s))
                      ? '2px solid #1976d2'
                      : '1px solid #e0e0e0',
                  }}
                  onClick={() => handleTemplateSelect(template)}
                >
                  <CardContent>
                    <Box display="flex" alignItems="center" mb={1}>
                      <ReportIcon sx={{ mr: 1 }} />
                      <Typography variant="h6">{template.name}</Typography>
                    </Box>
                    <Typography variant="body2" color="text.secondary" mb={2}>
                      {template.description}
                    </Typography>
                    <Box>
                      <Typography variant="caption" color="text.secondary">
                        包含章节:
                      </Typography>
                      <Box mt={1}>
                        {template.sections.map((section) => (
                          <Chip
                            key={section}
                            label={availableSections.find(s => s.id === section)?.name || section}
                            size="small"
                            sx={{ mr: 1, mb: 1 }}
                          />
                        ))}
                      </Box>
                    </Box>
                  </CardContent>
                </Card>
              </Grid>
            ))}
          </Grid>
        </Box>
      ),
    },
    {
      label: '基本设置',
      content: (
        <Box>
          <Typography variant="h6" gutterBottom>
            报告基本设置
          </Typography>
          <Grid container spacing={3}>
            <Grid item xs={12} md={6}>
              <TextField
                fullWidth
                label="报告名称"
                value={config.name}
                onChange={(e) => handleConfigChange('name', e.target.value)}
                required
              />
            </Grid>
            <Grid item xs={12} md={6}>
              <FormControl fullWidth>
                <InputLabel>报告类型</InputLabel>
                <Select
                  value={config.reportType}
                  onChange={(e) => handleConfigChange('reportType', e.target.value)}
                >
                  {reportTypes.map((type) => (
                    <MenuItem key={type.value} value={type.value}>
                      <Box display="flex" alignItems="center">
                        {type.icon}
                        <Typography sx={{ ml: 1 }}>{type.label}</Typography>
                      </Box>
                    </MenuItem>
                  ))}
                </Select>
              </FormControl>
            </Grid>
            <Grid item xs={12}>
              <TextField
                fullWidth
                label="报告描述"
                value={config.description}
                onChange={(e) => handleConfigChange('description', e.target.value)}
                multiline
                rows={3}
              />
            </Grid>
            <Grid item xs={12} md={6}>
              <TextField
                fullWidth
                label="开始日期"
                type="date"
                value={config.dateRange.start}
                onChange={(e) => handleConfigChange('dateRange', {
                  ...config.dateRange,
                  start: e.target.value,
                })}
                InputLabelProps={{ shrink: true }}
              />
            </Grid>
            <Grid item xs={12} md={6}>
              <TextField
                fullWidth
                label="结束日期"
                type="date"
                value={config.dateRange.end}
                onChange={(e) => handleConfigChange('dateRange', {
                  ...config.dateRange,
                  end: e.target.value,
                })}
                InputLabelProps={{ shrink: true }}
              />
            </Grid>
          </Grid>
        </Box>
      ),
    },
    {
      label: '选择章节',
      content: (
        <Box>
          <Typography variant="h6" gutterBottom>
            选择报告章节
          </Typography>
          <Grid container spacing={2}>
            {availableSections.map((section) => (
              <Grid item xs={12} md={6} key={section.id}>
                <Paper
                  sx={{
                    p: 2,
                    cursor: 'pointer',
                    border: config.sections.includes(section.id)
                      ? '2px solid #1976d2'
                      : '1px solid #e0e0e0',
                    backgroundColor: config.sections.includes(section.id)
                      ? '#f3f8ff'
                      : 'white',
                  }}
                  onClick={() => handleSectionToggle(section.id)}
                >
                  <Box display="flex" alignItems="center">
                    <CheckIcon
                      sx={{
                        mr: 1,
                        color: config.sections.includes(section.id) ? '#1976d2' : 'transparent',
                      }}
                    />
                    <Box>
                      <Typography variant="subtitle1">{section.name}</Typography>
                      <Typography variant="body2" color="text.secondary">
                        {section.description}
                      </Typography>
                    </Box>
                  </Box>
                </Paper>
              </Grid>
            ))}
          </Grid>
        </Box>
      ),
    },
    {
      label: '输出设置',
      content: (
        <Box>
          <Typography variant="h6" gutterBottom>
            输出格式和选项
          </Typography>
          <Grid container spacing={3}>
            <Grid item xs={12} md={6}>
              <FormControl fullWidth>
                <InputLabel>输出格式</InputLabel>
                <Select
                  value={config.format}
                  onChange={(e) => handleConfigChange('format', e.target.value)}
                >
                  {reportFormats.map((format) => (
                    <MenuItem key={format.value} value={format.value}>
                      <Box>
                        <Typography>{format.label}</Typography>
                        <Typography variant="caption" color="text.secondary">
                          {format.description}
                        </Typography>
                      </Box>
                    </MenuItem>
                  ))}
                </Select>
              </FormControl>
            </Grid>
            <Grid item xs={12}>
              <Typography variant="subtitle1" gutterBottom>
                报告选项
              </Typography>
              <Box>
                <Box display="flex" alignItems="center" mb={1}>
                  <CheckIcon sx={{ mr: 1, color: 'green' }} />
                  <Typography>包含图表和可视化</Typography>
                </Box>
                <Box display="flex" alignItems="center">
                  <CheckIcon sx={{ mr: 1, color: 'green' }} />
                  <Typography>包含改进建议</Typography>
                </Box>
              </Box>
            </Grid>
          </Grid>
        </Box>
      ),
    },
  ];

  return (
    <Box>
      <Card>
        <CardContent>
          <Box display="flex" alignItems="center" mb={3}>
            <ReportIcon sx={{ mr: 1, fontSize: 32 }} />
            <Typography variant="h4">报告生成器</Typography>
          </Box>

          {error && (
            <Alert severity="error" sx={{ mb: 2 }}>
              {error}
            </Alert>
          )}

          <Stepper activeStep={activeStep} orientation="vertical">
            {steps.map((step, index) => (
              <Step key={step.label}>
                <StepLabel>{step.label}</StepLabel>
                <StepContent>
                  {step.content}
                  <Box mt={2}>
                    <Button
                      variant="contained"
                      onClick={index === steps.length - 1 ? handleGenerate : handleNext}
                      disabled={loading}
                      sx={{ mr: 1 }}
                    >
                      {index === steps.length - 1 ? '生成报告' : '下一步'}
                    </Button>
                    {index > 0 && (
                      <Button onClick={handleBack}>
                        上一步
                      </Button>
                    )}
                  </Box>
                </StepContent>
              </Step>
            ))}
          </Stepper>

          {activeStep === steps.length && (
            <Box mt={3}>
              <Alert severity="success" sx={{ mb: 2 }}>
                报告配置完成！您可以选择预览、保存或直接生成报告。
              </Alert>
              <Box display="flex" gap={2}>
                <Button
                  variant="contained"
                  startIcon={<PreviewIcon />}
                  onClick={handlePreview}
                >
                  预览报告
                </Button>
                <Button
                  variant="outlined"
                  startIcon={<SaveIcon />}
                  onClick={handleSave}
                >
                  保存配置
                </Button>
                <Button
                  variant="contained"
                  startIcon={<DownloadIcon />}
                  onClick={handleGenerate}
                  disabled={loading}
                >
                  {loading ? <CircularProgress size={20} /> : '生成报告'}
                </Button>
              </Box>
            </Box>
          )}
        </CardContent>
      </Card>

      {/* 预览对话框 */}
      <Dialog
        open={previewDialog}
        onClose={() => setPreviewDialog(false)}
        maxWidth="md"
        fullWidth
      >
        <DialogTitle>报告预览</DialogTitle>
        <DialogContent>
          <Box>
            <Typography variant="h6" gutterBottom>
              {config.name}
            </Typography>
            <Typography variant="body2" color="text.secondary" gutterBottom>
              {config.description}
            </Typography>
            <Divider sx={{ my: 2 }} />
            <Typography variant="subtitle1" gutterBottom>
              报告配置
            </Typography>
            <List dense>
              <ListItem>
                <ListItemText
                  primary="报告类型"
                  secondary={reportTypes.find(t => t.value === config.reportType)?.label}
                />
              </ListItem>
              <ListItem>
                <ListItemText
                  primary="输出格式"
                  secondary={reportFormats.find(f => f.value === config.format)?.label}
                />
              </ListItem>
              <ListItem>
                <ListItemText
                  primary="日期范围"
                  secondary={`${config.dateRange.start} 至 ${config.dateRange.end}`}
                />
              </ListItem>
              <ListItem>
                <ListItemText
                  primary="包含章节"
                  secondary={config.sections.length > 0 ? config.sections.join(', ') : '无'}
                />
              </ListItem>
            </List>
          </Box>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setPreviewDialog(false)}>
            关闭
          </Button>
          <Button variant="contained" onClick={handleGenerate}>
            生成报告
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
};

export default ReportGenerator;
