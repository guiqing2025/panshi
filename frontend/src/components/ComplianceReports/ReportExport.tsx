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
  StepContent,
  Snackbar
} from '@mui/material';
import {
  FileDownload as FileDownloadIcon,
  Refresh as RefreshIcon,
  GetApp as GetAppIcon,
  Settings as SettingsIcon,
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
  Warning as WarningIcon,
  Info as InfoIcon,
  CloudDownload as CloudDownloadIcon,
  Check as CheckIcon
} from '@mui/icons-material';

interface ExportConfig {
  id: string;
  name: string;
  format: 'pdf' | 'excel' | 'word' | 'csv' | 'json';
  compression: 'none' | 'zip' | 'rar';
  password?: string;
  watermark?: string;
  includeCharts: boolean;
  includeMetadata: boolean;
  includeAttachments: boolean;
  emailNotification: boolean;
  emailRecipients: string[];
  scheduleExport?: {
    enabled: boolean;
    frequency: 'daily' | 'weekly' | 'monthly';
    time: string;
    days?: number[];
  };
  filters: {
    dateRange: {
      start: string;
      end: string;
    };
    reportTypes: string[];
    departments: string[];
    authors: string[];
  };
}

interface ExportJob {
  id: string;
  name: string;
  status: 'pending' | 'processing' | 'completed' | 'failed';
  progress: number;
  createdAt: string;
  completedAt?: string;
  fileSize?: number;
  downloadUrl?: string;
  error?: string;
}

interface ReportExportProps {
  reports?: any[];
  onExport?: (config: ExportConfig) => void;
  onSchedule?: (config: ExportConfig) => void;
  onDownload?: (job: ExportJob) => void;
}

const ReportExport: React.FC<ReportExportProps> = ({
  reports = [],
  onExport,
  onSchedule,
  onDownload,
}) => {
  const [activeStep, setActiveStep] = useState(0);
  const [config, setConfig] = useState<ExportConfig>({
    id: '',
    name: '',
    format: 'pdf',
    compression: 'none',
    includeCharts: true,
    includeMetadata: true,
    includeAttachments: false,
    emailNotification: false,
    emailRecipients: [],
    filters: {
      dateRange: {
        start: format(new Date(Date.now() - 30 * 24 * 60 * 60 * 1000), 'yyyy-MM-dd'),
        end: format(new Date(), 'yyyy-MM-dd'),
      },
      reportTypes: [],
      departments: [],
      authors: [],
    },
  });

  const [exportJobs, setExportJobs] = useState<ExportJob[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);
  const [previewDialog, setPreviewDialog] = useState(false);
  const [scheduleDialog, setScheduleDialog] = useState(false);

  // 导出格式选项
  const exportFormats = [
    { value: 'pdf', label: 'PDF', description: '适合打印和分享', icon: <FileDownloadIcon /> },
    { value: 'excel', label: 'Excel', description: '适合数据分析', icon: <FileDownloadIcon /> },
    { value: 'word', label: 'Word', description: '适合编辑和协作', icon: <FileDownloadIcon /> },
    { value: 'csv', label: 'CSV', description: '适合数据导入', icon: <FileDownloadIcon /> },
    { value: 'json', label: 'JSON', description: '适合系统集成', icon: <FileDownloadIcon /> },
  ];

  // 压缩选项
  const compressionOptions = [
    { value: 'none', label: '无压缩', description: '保持原始格式' },
    { value: 'zip', label: 'ZIP压缩', description: '标准压缩格式' },
    { value: 'rar', label: 'RAR压缩', description: '高压缩比' },
  ];

  // 报告类型选项
  const reportTypes = [
    { value: 'compliance', label: '合规性报告' },
    { value: 'risk', label: '风险评估报告' },
    { value: 'audit', label: '审计报告' },
    { value: 'performance', label: '性能报告' },
  ];

  // 部门选项
  const departments = [
    { value: 'it', label: '信息技术部' },
    { value: 'hr', label: '人力资源部' },
    { value: 'finance', label: '财务部' },
    { value: 'legal', label: '法务部' },
    { value: 'operations', label: '运营部' },
  ];

  // 作者选项
  const authors = [
    { value: 'user1', label: '张三' },
    { value: 'user2', label: '李四' },
    { value: 'user3', label: '王五' },
    { value: 'user4', label: '赵六' },
  ];

  useEffect(() => {
    loadExportJobs();
  }, []);

  const loadExportJobs = () => {
    // 模拟加载导出任务
    const mockJobs: ExportJob[] = [
      {
        id: '1',
        name: '2024年第一季度报告导出',
        status: 'completed',
        progress: 100,
        createdAt: '2024-01-20T10:00:00Z',
        completedAt: '2024-01-20T10:05:00Z',
        fileSize: 2048576,
        downloadUrl: '/downloads/reports/q1-2024.zip',
      },
      {
        id: '2',
        name: '合规性报告批量导出',
        status: 'processing',
        progress: 65,
        createdAt: '2024-01-22T14:30:00Z',
      },
      {
        id: '3',
        name: '风险评估报告导出',
        status: 'failed',
        progress: 0,
        createdAt: '2024-01-22T15:00:00Z',
        error: '文件生成失败，请重试',
      },
    ];
    setExportJobs(mockJobs);
  };

  const handleNext = () => {
    setActiveStep((prevStep) => prevStep + 1);
  };

  const handleBack = () => {
    setActiveStep((prevStep) => prevStep - 1);
  };

  const handleConfigChange = (field: keyof ExportConfig, value: any) => {
    setConfig((prev) => ({
      ...prev,
      [field]: value,
    }));
  };

  const handleFilterChange = (filterType: keyof ExportConfig['filters'], value: any) => {
    setConfig((prev) => ({
      ...prev,
      filters: {
        ...prev.filters,
        [filterType]: value,
      },
    }));
  };

  const handleEmailRecipientsChange = (recipients: string) => {
    const emailList = recipients.split(',').map(email => email.trim()).filter(email => email);
    setConfig((prev) => ({
      ...prev,
      emailRecipients: emailList,
    }));
  };

  const handleExport = async () => {
    setLoading(true);
    setError(null);

    try {
      // 模拟导出过程
      await new Promise((resolve) => setTimeout(resolve, 3000));
      
      if (onExport) {
        onExport(config);
      }
      
      setSuccess('导出任务已创建，请稍后查看结果');
      setLoading(false);
    } catch (err) {
      setError('导出失败，请重试');
      setLoading(false);
    }
  };

  const handleSchedule = () => {
    if (onSchedule) {
      onSchedule(config);
    }
    setScheduleDialog(true);
  };

  const handleDownload = (job: ExportJob) => {
    if (onDownload) {
      onDownload(job);
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'completed':
        return 'success';
      case 'processing':
        return 'warning';
      case 'failed':
        return 'error';
      default:
        return 'default';
    }
  };

  const getStatusText = (status: string) => {
    switch (status) {
      case 'completed':
        return '已完成';
      case 'processing':
        return '处理中';
      case 'failed':
        return '失败';
      case 'pending':
        return '等待中';
      default:
        return status;
    }
  };

  const formatFileSize = (bytes: number) => {
    if (bytes === 0) return '0 B';
    const k = 1024;
    const sizes = ['B', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  const steps = [
    {
      label: '选择报告',
      content: (
        <Box>
          <Typography variant="h6" gutterBottom>
            选择要导出的报告
          </Typography>
          <Grid container spacing={2}>
            <Grid item xs={12} md={6}>
              <TextField
                fullWidth
                label="导出名称"
                value={config.name}
                onChange={(e) => handleConfigChange('name', e.target.value)}
                required
              />
            </Grid>
            <Grid item xs={12} md={6}>
              <FormControl fullWidth>
                <InputLabel>报告类型</InputLabel>
                <Select
                  multiple
                  value={config.filters.reportTypes}
                  onChange={(e) => handleFilterChange('reportTypes', e.target.value)}
                >
                  {reportTypes.map((type) => (
                    <MenuItem key={type.value} value={type.value}>
                      {type.label}
                    </MenuItem>
                  ))}
                </Select>
              </FormControl>
            </Grid>
            <Grid item xs={12} md={6}>
              <TextField
                fullWidth
                label="开始日期"
                type="date"
                value={config.filters.dateRange.start}
                onChange={(e) => handleFilterChange('dateRange', {
                  ...config.filters.dateRange,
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
                value={config.filters.dateRange.end}
                onChange={(e) => handleFilterChange('dateRange', {
                  ...config.filters.dateRange,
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
      label: '导出设置',
      content: (
        <Box>
          <Typography variant="h6" gutterBottom>
            导出格式和选项
          </Typography>
          <Grid container spacing={3}>
            <Grid item xs={12} md={6}>
              <FormControl fullWidth>
                <InputLabel>导出格式</InputLabel>
                <Select
                  value={config.format}
                  onChange={(e) => handleConfigChange('format', e.target.value)}
                >
                  {exportFormats.map((format) => (
                    <MenuItem key={format.value} value={format.value}>
                      <Box display="flex" alignItems="center">
                        {format.icon}
                        <Box ml={1}>
                          <Typography>{format.label}</Typography>
                          <Typography variant="caption" color="text.secondary">
                            {format.description}
                          </Typography>
                        </Box>
                      </Box>
                    </MenuItem>
                  ))}
                </Select>
              </FormControl>
            </Grid>
            <Grid item xs={12} md={6}>
              <FormControl fullWidth>
                <InputLabel>压缩格式</InputLabel>
                <Select
                  value={config.compression}
                  onChange={(e) => handleConfigChange('compression', e.target.value)}
                >
                  {compressionOptions.map((option) => (
                    <MenuItem key={option.value} value={option.value}>
                      <Box>
                        <Typography>{option.label}</Typography>
                        <Typography variant="caption" color="text.secondary">
                          {option.description}
                        </Typography>
                      </Box>
                    </MenuItem>
                  ))}
                </Select>
              </FormControl>
            </Grid>
            <Grid item xs={12}>
              <Typography variant="subtitle1" gutterBottom>
                导出选项
              </Typography>
              <FormGroup>
                <FormControlLabel
                  control={
                    <Checkbox
                      checked={config.includeCharts}
                      onChange={(e) => handleConfigChange('includeCharts', e.target.checked)}
                    />
                  }
                  label="包含图表和可视化"
                />
                <FormControlLabel
                  control={
                    <Checkbox
                      checked={config.includeMetadata}
                      onChange={(e) => handleConfigChange('includeMetadata', e.target.checked)}
                    />
                  }
                  label="包含元数据"
                />
                <FormControlLabel
                  control={
                    <Checkbox
                      checked={config.includeAttachments}
                      onChange={(e) => handleConfigChange('includeAttachments', e.target.checked)}
                    />
                  }
                  label="包含附件"
                />
              </FormGroup>
            </Grid>
            <Grid item xs={12}>
              <TextField
                fullWidth
                label="水印文本（可选）"
                value={config.watermark || ''}
                onChange={(e) => handleConfigChange('watermark', e.target.value)}
                placeholder="例如：机密文档"
              />
            </Grid>
            <Grid item xs={12}>
              <TextField
                fullWidth
                label="密码保护（可选）"
                type="password"
                value={config.password || ''}
                onChange={(e) => handleConfigChange('password', e.target.value)}
                placeholder="设置密码以保护导出文件"
              />
            </Grid>
          </Grid>
        </Box>
      ),
    },
    {
      label: '通知设置',
      content: (
        <Box>
          <Typography variant="h6" gutterBottom>
            导出完成通知
          </Typography>
          <Grid container spacing={3}>
            <Grid item xs={12}>
              <FormControlLabel
                control={
                  <Checkbox
                    checked={config.emailNotification}
                    onChange={(e) => handleConfigChange('emailNotification', e.target.checked)}
                  />
                }
                label="发送邮件通知"
              />
            </Grid>
            {config.emailNotification && (
              <Grid item xs={12}>
                <TextField
                  fullWidth
                  label="收件人邮箱"
                  value={config.emailRecipients.join(', ')}
                  onChange={(e) => handleEmailRecipientsChange(e.target.value)}
                  placeholder="user1@example.com, user2@example.com"
                  helperText="多个邮箱请用逗号分隔"
                />
              </Grid>
            )}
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
            <DownloadIcon sx={{ mr: 1, fontSize: 32 }} />
            <Typography variant="h4">报告导出</Typography>
          </Box>

          {error && (
            <Alert severity="error" sx={{ mb: 2 }} onClose={() => setError(null)}>
              {error}
            </Alert>
          )}

          {success && (
            <Alert severity="success" sx={{ mb: 2 }} onClose={() => setSuccess(null)}>
              {success}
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
                      onClick={index === steps.length - 1 ? handleExport : handleNext}
                      disabled={loading}
                      sx={{ mr: 1 }}
                    >
                      {index === steps.length - 1 ? '开始导出' : '下一步'}
                    </Button>
                    {index > 0 && (
                      <Button onClick={handleBack}>
                        上一步
                      </Button>
                    )}
                    {index === steps.length - 1 && (
                      <Button
                        variant="outlined"
                        startIcon={<ScheduleIcon />}
                        onClick={handleSchedule}
                        sx={{ ml: 1 }}
                      >
                        定时导出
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
                导出配置完成！您可以选择立即导出或设置定时导出。
              </Alert>
              <Box display="flex" gap={2}>
                <Button
                  variant="contained"
                  startIcon={<DownloadIcon />}
                  onClick={handleExport}
                  disabled={loading}
                >
                  {loading ? <CircularProgress size={20} /> : '立即导出'}
                </Button>
                <Button
                  variant="outlined"
                  startIcon={<ScheduleIcon />}
                  onClick={handleSchedule}
                >
                  定时导出
                </Button>
              </Box>
            </Box>
          )}
        </CardContent>
      </Card>

      {/* 导出任务列表 */}
      <Card sx={{ mt: 3 }}>
        <CardContent>
          <Typography variant="h6" gutterBottom>
            导出任务
          </Typography>
          {exportJobs.length === 0 ? (
            <Box textAlign="center" py={4}>
              <CloudDownloadIcon sx={{ fontSize: 64, color: 'text.secondary', mb: 2 }} />
              <Typography variant="h6" color="text.secondary">
                暂无导出任务
              </Typography>
            </Box>
          ) : (
            <List>
              {exportJobs.map((job) => (
                <React.Fragment key={job.id}>
                  <ListItem>
                    <ListItemIcon>
                      {job.status === 'completed' && <CheckIcon color="success" />}
                      {job.status === 'processing' && <CircularProgress size={24} />}
                      {job.status === 'failed' && <ErrorIcon color="error" />}
                      {job.status === 'pending' && <ScheduleIcon color="warning" />}
                    </ListItemIcon>
                    <ListItemText
                      primary={job.name}
                      secondary={
                        <Box>
                          <Typography variant="body2" color="text.secondary">
                            状态: {getStatusText(job.status)}
                          </Typography>
                          {job.status === 'processing' && (
                            <LinearProgress
                              variant="determinate"
                              value={job.progress}
                              sx={{ mt: 1, width: 200 }}
                            />
                          )}
                          {job.fileSize && (
                            <Typography variant="caption" color="text.secondary">
                              文件大小: {formatFileSize(job.fileSize)}
                            </Typography>
                          )}
                          {job.error && (
                            <Typography variant="caption" color="error">
                              {job.error}
                            </Typography>
                          )}
                        </Box>
                      }
                    />
                    <Box display="flex" alignItems="center" gap={1}>
                      {job.status === 'completed' && job.downloadUrl && (
                        <Button
                          size="small"
                          startIcon={<GetAppIcon />}
                          onClick={() => handleDownload(job)}
                        >
                          下载
                        </Button>
                      )}
                      {job.status === 'failed' && (
                        <Button
                          size="small"
                          variant="outlined"
                          onClick={() => handleExport()}
                        >
                          重试
                        </Button>
                      )}
                    </Box>
                  </ListItem>
                  <Divider />
                </React.Fragment>
              ))}
            </List>
          )}
        </CardContent>
      </Card>

      {/* 定时导出对话框 */}
      <Dialog
        open={scheduleDialog}
        onClose={() => setScheduleDialog(false)}
        maxWidth="sm"
        fullWidth
      >
        <DialogTitle>设置定时导出</DialogTitle>
        <DialogContent>
          <Box>
            <FormControlLabel
              control={
                <Checkbox
                  checked={config.scheduleExport?.enabled || false}
                  onChange={(e) => handleConfigChange('scheduleExport', {
                    ...config.scheduleExport,
                    enabled: e.target.checked,
                  })}
                />
              }
              label="启用定时导出"
            />
            {config.scheduleExport?.enabled && (
              <Box mt={2}>
                <Grid container spacing={2}>
                  <Grid item xs={6}>
                    <FormControl fullWidth>
                      <InputLabel>频率</InputLabel>
                      <Select
                        value={config.scheduleExport?.frequency || 'daily'}
                        onChange={(e) => handleConfigChange('scheduleExport', {
                          ...config.scheduleExport,
                          frequency: e.target.value,
                        })}
                      >
                        <MenuItem value="daily">每日</MenuItem>
                        <MenuItem value="weekly">每周</MenuItem>
                        <MenuItem value="monthly">每月</MenuItem>
                      </Select>
                    </FormControl>
                  </Grid>
                  <Grid item xs={6}>
                    <TextField
                      fullWidth
                      label="时间"
                      type="time"
                      value={config.scheduleExport?.time || '09:00'}
                      onChange={(e) => handleConfigChange('scheduleExport', {
                        ...config.scheduleExport,
                        time: e.target.value,
                      })}
                      InputLabelProps={{ shrink: true }}
                    />
                  </Grid>
                </Grid>
              </Box>
            )}
          </Box>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setScheduleDialog(false)}>
            取消
          </Button>
          <Button variant="contained" onClick={() => setScheduleDialog(false)}>
            保存设置
          </Button>
        </DialogActions>
      </Dialog>

      {/* 成功提示 */}
      <Snackbar
        open={!!success}
        autoHideDuration={6000}
        onClose={() => setSuccess(null)}
        message={success}
      />
    </Box>
  );
};

export default ReportExport;
