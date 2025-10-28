import React, { useState, useEffect } from 'react';
import {
  Refresh as RefreshIcon,
  Visibility as VisibilityIcon,
  CheckCircle as CheckCircleIcon,
  Save as SaveIcon,
  Settings as SettingsIcon
} from '@mui/icons-material';
import {
  Box,
  Card,
  CardContent,
  Typography,
  Grid,
  Button,
  Chip,
  Alert,
  CircularProgress,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
  IconButton,
  Tooltip,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  FormControlLabel,
  Switch,
  List,
  ListItem,
  ListItemText,
  ListItemIcon,
  Divider,
  LinearProgress,
  Box as MuiBox,
} from '@mui/material';
import {
  Security,
  Warning,
  CheckCircle,
  Error,
  Info,
  Assessment,
  Rule,
  Visibility,
  Download,
  Refresh,
  FilterList,
  Add,
  Edit,
  Delete,
  TrendingUp,
  TrendingDown,
  TrendingFlat,
  Notifications,
  NotificationsActive,
  Schedule,
  Timeline,
  BarChart,
  PieChart,
  TableChart,
} from '@mui/icons-material';
import { useTheme } from '@mui/material/styles';

interface ComplianceMonitoringPageProps {
  userId?: string;
  onMonitoringUpdate?: (data: any) => void;
}

interface ComplianceMonitoring {
  id: string;
  user_id: string;
  monitoring_enabled: boolean;
  scan_frequency: number;
  alert_threshold: number;
  industry_type: string;
  custom_rules: any[];
  created_at: string;
  updated_at: string;
}

interface ComplianceAlert {
  id: string;
  user_id: string;
  alert_type: string;
  severity: 'low' | 'medium' | 'high' | 'critical';
  title: string;
  description: string;
  source: string;
  is_resolved: boolean;
  resolution_notes: string;
  created_at: string;
  updated_at: string;
}

interface ComplianceStatistics {
  id: string;
  user_id: string;
  snapshot_date: string;
  total_analyses: number;
  compliant_analyses: number;
  non_compliant_analyses: number;
  high_risk_analyses: number;
  average_risk_score: number;
  risk_distribution: any;
  industry_distribution: any;
  violation_types: any;
  created_at: string;
}

const ComplianceMonitoringPage: React.FC<ComplianceMonitoringPageProps> = ({
  userId = 'test-user-id',
  onMonitoringUpdate,
}) => {
  const theme = useTheme();
  const [loading, setLoading] = useState(false);
  const [monitoring, setMonitoring] = useState<ComplianceMonitoring | null>(null);
  const [alerts, setAlerts] = useState<ComplianceAlert[]>([]);
  const [statistics, setStatistics] = useState<ComplianceStatistics[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [showConfigDialog, setShowConfigDialog] = useState(false);
  const [showAlertDialog, setShowAlertDialog] = useState(false);
  const [selectedAlert, setSelectedAlert] = useState<ComplianceAlert | null>(null);
  const [monitoringEnabled, setMonitoringEnabled] = useState(false);
  const [scanFrequency, setScanFrequency] = useState(3600);
  const [alertThreshold, setAlertThreshold] = useState(70);
  const [industryType, setIndustryType] = useState('general');

  // 获取监控配置
  const fetchMonitoringConfig = async () => {
    try {
      const response = await fetch(`/api/v1/compliance/monitoring-config?user_id=${userId}`);
      if (response.ok) {
        const data = await response.json();
        setMonitoring(data.config);
        if (data.config) {
          setMonitoringEnabled(data.config.monitoring_enabled);
          setScanFrequency(data.config.scan_frequency);
          setAlertThreshold(data.config.alert_threshold);
          setIndustryType(data.config.industry_type);
        }
      }
    } catch (err) {
      console.error('获取监控配置失败:', err);
    }
  };

  // 获取风险告警
  const fetchAlerts = async () => {
    try {
      const response = await fetch(`/api/v1/compliance/alerts?user_id=${userId}`);
      if (response.ok) {
        const data = await response.json();
        setAlerts(data.alerts || []);
      }
    } catch (err) {
      console.error('获取风险告警失败:', err);
    }
  };

  // 获取统计信息
  const fetchStatistics = async () => {
    try {
      const response = await fetch(`/api/v1/compliance/statistics?user_id=${userId}`);
      if (response.ok) {
        const data = await response.json();
        setStatistics(data.statistics || []);
      }
    } catch (err) {
      console.error('获取统计信息失败:', err);
    }
  };

  // 更新监控配置
  const updateMonitoringConfig = async () => {
    setLoading(true);
    setError(null);

    try {
      const response = await fetch('/api/v1/compliance/monitoring-config', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('token')}`,
        },
        body: JSON.stringify({
          user_id: userId,
          monitoring_enabled: monitoringEnabled,
          scan_frequency: scanFrequency,
          alert_threshold: alertThreshold,
          industry_type: industryType,
        }),
      });

      if (response.ok) {
        const result = await response.json();
        setMonitoring(result.config);
        onMonitoringUpdate?.(result);
        setShowConfigDialog(false);
      } else {
        const errorData = await response.json();
        setError(errorData.detail || '更新监控配置失败');
      }
    } catch (err) {
      setError('网络错误，请稍后重试');
      console.error('更新监控配置失败:', err);
    } finally {
      setLoading(false);
    }
  };

  // 解决告警
  const resolveAlert = async (alertId: string, resolutionNotes: string) => {
    try {
      const response = await fetch(`/api/v1/compliance/alerts/${alertId}/resolve`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('token')}`,
        },
        body: JSON.stringify({
          resolution_notes: resolutionNotes,
        }),
      });

      if (response.ok) {
        setAlerts(prev => prev.map(alert => 
          alert.id === alertId 
            ? { ...alert, is_resolved: true, resolution_notes: resolutionNotes }
            : alert
        ));
        setShowAlertDialog(false);
        setSelectedAlert(null);
      }
    } catch (err) {
      console.error('解决告警失败:', err);
    }
  };

  useEffect(() => {
    fetchMonitoringConfig();
    fetchAlerts();
    fetchStatistics();
  }, [userId]);

  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case 'low':
        return theme.palette.success.main;
      case 'medium':
        return theme.palette.warning.main;
      case 'high':
        return theme.palette.error.main;
      case 'critical':
        return theme.palette.error.dark;
      default:
        return theme.palette.grey[500];
    }
  };

  const getSeverityIcon = (severity: string) => {
    switch (severity) {
      case 'low':
        return <CheckCircle color="success" />;
      case 'medium':
        return <Warning color="warning" />;
      case 'high':
        return <Error color="error" />;
      case 'critical':
        return <Error color="error" />;
      default:
        return <Info color="info" />;
    }
  };

  const renderMonitoringOverview = () => (
    <Grid container spacing={3}>
      <Grid item xs={12} md={6}>
        <Card>
          <CardContent>
            <Typography variant="h6" gutterBottom>
              监控状态
            </Typography>
            {monitoring ? (
              <Box>
                <Box display="flex" alignItems="center" mb={2}>
                  <Typography variant="body1" mr={1}>
                    监控状态:
                  </Typography>
                  <Chip
                    label={monitoring.monitoring_enabled ? '启用' : '禁用'}
                    color={monitoring.monitoring_enabled ? 'success' : 'default'}
                    icon={monitoring.monitoring_enabled ? <NotificationsActive /> : <Notifications />}
                  />
                </Box>
                <Box display="flex" alignItems="center" mb={2}>
                  <Typography variant="body1" mr={1}>
                    扫描频率:
                  </Typography>
                  <Typography variant="body2">
                    {monitoring.scan_frequency / 3600} 小时
                  </Typography>
                </Box>
                <Box display="flex" alignItems="center" mb={2}>
                  <Typography variant="body1" mr={1}>
                    告警阈值:
                  </Typography>
                  <Typography variant="body2">
                    {monitoring.alert_threshold}%
                  </Typography>
                </Box>
                <Typography variant="body2" color="textSecondary">
                  行业类型: {monitoring.industry_type}
                </Typography>
              </Box>
            ) : (
              <Typography color="textSecondary">
                未配置监控
              </Typography>
            )}
          </CardContent>
        </Card>
      </Grid>
      
      <Grid item xs={12} md={6}>
        <Card>
          <CardContent>
            <Typography variant="h6" gutterBottom>
              告警统计
            </Typography>
            <Box display="flex" justifyContent="space-between" mb={1}>
              <Typography variant="body2">总告警数</Typography>
              <Typography variant="body2">{alerts.length}</Typography>
            </Box>
            <Box display="flex" justifyContent="space-between" mb={1}>
              <Typography variant="body2">未解决</Typography>
              <Typography variant="body2">
                {alerts.filter(a => !a.is_resolved).length}
              </Typography>
            </Box>
            <Box display="flex" justifyContent="space-between" mb={1}>
              <Typography variant="body2">严重告警</Typography>
              <Typography variant="body2">
                {alerts.filter(a => a.severity === 'critical').length}
              </Typography>
            </Box>
            <Box display="flex" justifyContent="space-between" mb={1}>
              <Typography variant="body2">高风险告警</Typography>
              <Typography variant="body2">
                {alerts.filter(a => a.severity === 'high').length}
              </Typography>
            </Box>
          </CardContent>
        </Card>
      </Grid>
    </Grid>
  );

  const renderAlerts = () => (
    <Box>
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={2}>
        <Typography variant="h6">
          风险告警 ({alerts.length})
        </Typography>
        <Button
          variant="outlined"
          startIcon={<RefreshIcon />}
          onClick={fetchAlerts}
        >
          刷新
        </Button>
      </Box>
      
      {alerts.length > 0 ? (
        <TableContainer component={Paper}>
          <Table>
            <TableHead>
              <TableRow>
                <TableCell>告警类型</TableCell>
                <TableCell>严重程度</TableCell>
                <TableCell>标题</TableCell>
                <TableCell>来源</TableCell>
                <TableCell>状态</TableCell>
                <TableCell>创建时间</TableCell>
                <TableCell>操作</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {alerts.map((alert) => (
                <TableRow key={alert.id}>
                  <TableCell>
                    <Chip
                      label={alert.alert_type}
                      size="small"
                      color="primary"
                    />
                  </TableCell>
                  <TableCell>
                    <Box display="flex" alignItems="center">
                      {getSeverityIcon(alert.severity)}
                      <Chip
                        label={alert.severity}
                        size="small"
                        style={{ backgroundColor: getSeverityColor(alert.severity) }}
                        sx={{ ml: 1 }}
                      />
                    </Box>
                  </TableCell>
                  <TableCell>
                    <Typography variant="body2" noWrap>
                      {alert.title}
                    </Typography>
                  </TableCell>
                  <TableCell>
                    <Typography variant="body2">
                      {alert.source}
                    </Typography>
                  </TableCell>
                  <TableCell>
                    <Chip
                      label={alert.is_resolved ? '已解决' : '未解决'}
                      color={alert.is_resolved ? 'success' : 'warning'}
                      size="small"
                    />
                  </TableCell>
                  <TableCell>
                    <Typography variant="body2">
                      {new Date(alert.created_at).toLocaleString()}
                    </Typography>
                  </TableCell>
                  <TableCell>
                    <Box display="flex" gap={1}>
                      <Tooltip title="查看详情">
                        <IconButton
                          size="small"
                          onClick={() => {
                            setSelectedAlert(alert);
                            setShowAlertDialog(true);
                          }}
                        >
                          <VisibilityIcon />
                        </IconButton>
                      </Tooltip>
                      {!alert.is_resolved && (
                        <Tooltip title="解决告警">
                          <IconButton
                            size="small"
                            onClick={() => {
                              setSelectedAlert(alert);
                              setShowAlertDialog(true);
                            }}
                          >
                            <CheckCircleIcon />
                          </IconButton>
                        </Tooltip>
                      )}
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
            暂无风险告警
          </Typography>
        </Box>
      )}
    </Box>
  );

  const renderStatistics = () => (
    <Box>
      <Typography variant="h6" gutterBottom>
        合规统计
      </Typography>
      
      {statistics.length > 0 ? (
        <Grid container spacing={2}>
          {statistics.map((stat, index) => (
            <Grid item xs={12} md={6} key={index}>
              <Card>
                <CardContent>
                  <Typography variant="h6" gutterBottom>
                    {new Date(stat.snapshot_date).toLocaleDateString()}
                  </Typography>
                  <Box display="flex" justifyContent="space-between" mb={1}>
                    <Typography variant="body2">总分析数</Typography>
                    <Typography variant="body2">{stat.total_analyses}</Typography>
                  </Box>
                  <Box display="flex" justifyContent="space-between" mb={1}>
                    <Typography variant="body2">合规分析</Typography>
                    <Typography variant="body2">{stat.compliant_analyses}</Typography>
                  </Box>
                  <Box display="flex" justifyContent="space-between" mb={1}>
                    <Typography variant="body2">不合规分析</Typography>
                    <Typography variant="body2">{stat.non_compliant_analyses}</Typography>
                  </Box>
                  <Box display="flex" justifyContent="space-between" mb={1}>
                    <Typography variant="body2">高风险分析</Typography>
                    <Typography variant="body2">{stat.high_risk_analyses}</Typography>
                  </Box>
                  <Box display="flex" justifyContent="space-between" mb={1}>
                    <Typography variant="body2">平均风险评分</Typography>
                    <Typography variant="body2">{stat.average_risk_score.toFixed(1)}</Typography>
                  </Box>
                </CardContent>
              </Card>
            </Grid>
          ))}
        </Grid>
      ) : (
        <Typography color="textSecondary">
          暂无统计数据
        </Typography>
      )}
    </Box>
  );

  const renderConfigDialog = () => (
    <Dialog
      open={showConfigDialog}
      onClose={() => setShowConfigDialog(false)}
      maxWidth="md"
      fullWidth
    >
      <DialogTitle>
        监控配置
      </DialogTitle>
      <DialogContent>
        <Box sx={{ pt: 2 }}>
          <FormControlLabel
            control={
              <Switch
                checked={monitoringEnabled}
                onChange={(e) => setMonitoringEnabled(e.target.checked)}
                color="primary"
              />
            }
            label="启用监控"
            sx={{ mb: 2 }}
          />
          
          <FormControl fullWidth sx={{ mb: 2 }}>
            <InputLabel>扫描频率</InputLabel>
            <Select
              value={scanFrequency}
              onChange={(e) => setScanFrequency(Number(e.target.value))}
              label="扫描频率"
            >
              <MenuItem value={3600}>1小时</MenuItem>
              <MenuItem value={7200}>2小时</MenuItem>
              <MenuItem value={14400}>4小时</MenuItem>
              <MenuItem value={86400}>24小时</MenuItem>
            </Select>
          </FormControl>
          
          <FormControl fullWidth sx={{ mb: 2 }}>
            <InputLabel>告警阈值</InputLabel>
            <Select
              value={alertThreshold}
              onChange={(e) => setAlertThreshold(Number(e.target.value))}
              label="告警阈值"
            >
              <MenuItem value={50}>50%</MenuItem>
              <MenuItem value={60}>60%</MenuItem>
              <MenuItem value={70}>70%</MenuItem>
              <MenuItem value={80}>80%</MenuItem>
              <MenuItem value={90}>90%</MenuItem>
            </Select>
          </FormControl>
          
          <FormControl fullWidth sx={{ mb: 2 }}>
            <InputLabel>行业类型</InputLabel>
            <Select
              value={industryType}
              onChange={(e) => setIndustryType(e.target.value)}
              label="行业类型"
            >
              <MenuItem value="general">通用</MenuItem>
              <MenuItem value="healthcare">医疗</MenuItem>
              <MenuItem value="financial">金融</MenuItem>
              <MenuItem value="education">教育</MenuItem>
              <MenuItem value="government">政府</MenuItem>
            </Select>
          </FormControl>
        </Box>
      </DialogContent>
      <DialogActions>
        <Button onClick={() => setShowConfigDialog(false)}>
          取消
        </Button>
        <Button
          variant="contained"
          onClick={updateMonitoringConfig}
          disabled={loading}
          startIcon={loading ? <CircularProgress size={20} /> : <SaveIcon />}
        >
          {loading ? '保存中...' : '保存'}
        </Button>
      </DialogActions>
    </Dialog>
  );

  const renderAlertDialog = () => (
    <Dialog
      open={showAlertDialog}
      onClose={() => setShowAlertDialog(false)}
      maxWidth="md"
      fullWidth
    >
      <DialogTitle>
        告警详情
      </DialogTitle>
      <DialogContent>
        {selectedAlert && (
          <Box sx={{ mt: 2 }}>
            <Typography variant="h6" gutterBottom>
              {selectedAlert.title}
            </Typography>
            <Typography variant="body2" color="textSecondary" gutterBottom>
              类型: {selectedAlert.alert_type} | 严重程度: {selectedAlert.severity}
            </Typography>
            <Typography variant="body2" gutterBottom>
              {selectedAlert.description}
            </Typography>
            <Box display="flex" gap={2} mt={2}>
              <Chip
                label={selectedAlert.severity}
                style={{ backgroundColor: getSeverityColor(selectedAlert.severity) }}
              />
              <Chip
                label={selectedAlert.is_resolved ? '已解决' : '未解决'}
                color={selectedAlert.is_resolved ? 'success' : 'warning'}
              />
            </Box>
            {selectedAlert.is_resolved && selectedAlert.resolution_notes && (
              <Box mt={2}>
                <Typography variant="subtitle2" gutterBottom>
                  解决说明:
                </Typography>
                <Typography variant="body2">
                  {selectedAlert.resolution_notes}
                </Typography>
              </Box>
            )}
          </Box>
        )}
      </DialogContent>
      <DialogActions>
        <Button onClick={() => setShowAlertDialog(false)}>
          关闭
        </Button>
        {selectedAlert && !selectedAlert.is_resolved && (
          <Button
            variant="contained"
            onClick={() => {
              const notes = prompt('请输入解决说明:');
              if (notes) {
                resolveAlert(selectedAlert.id, notes);
              }
            }}
          >
            解决告警
          </Button>
        )}
      </DialogActions>
    </Dialog>
  );

  return (
    <Box sx={{ p: 3 }}>
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={3}>
        <Typography variant="h4" component="h1">
          合规监控
        </Typography>
        <Box>
          <Button
            variant="contained"
            startIcon={<SettingsIcon />}
            onClick={() => setShowConfigDialog(true)}
            sx={{ mr: 1 }}
          >
            配置监控
          </Button>
          <Button
            variant="outlined"
            startIcon={<RefreshIcon />}
            onClick={() => {
              fetchMonitoringConfig();
              fetchAlerts();
              fetchStatistics();
            }}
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

      <Box sx={{ mb: 3 }}>
        {renderMonitoringOverview()}
      </Box>

      <Box sx={{ mb: 3 }}>
        {renderAlerts()}
      </Box>

      <Box>
        {renderStatistics()}
      </Box>

      {renderConfigDialog()}
      {renderAlertDialog()}
    </Box>
  );
};

export default ComplianceMonitoringPage;
