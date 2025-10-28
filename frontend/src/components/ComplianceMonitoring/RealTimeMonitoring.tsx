import React, { useState, useEffect, useRef } from 'react';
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
  Badge,
  FormControlLabel,
  Switch,
  Tabs,
  Tab,
  Slider
} from '@mui/material';
import {
  Check as CheckIcon,
  Warning as WarningIcon,
  Error as ErrorIcon,
  Info as InfoIcon,
  TrendingUp as TrendingUpIcon,
  TrendingDown as TrendingDownIcon,
  TrendingFlat as TrendingFlatIcon,
  Refresh as RefreshIcon,
  GetApp as GetAppIcon,
  Settings as SettingsIcon,
  Monitor as MonitorIcon,
  Notifications as NotificationsIcon
} from '@mui/icons-material';

interface MonitoringMetric {
  id: string;
  name: string;
  value: number;
  unit: string;
  status: 'normal' | 'warning' | 'critical' | 'error';
  trend: 'up' | 'down' | 'stable';
  change: number;
  threshold: {
    warning: number;
    critical: number;
  };
  lastUpdated: string;
  description: string;
}

interface MonitoringAlert {
  id: string;
  type: 'warning' | 'error' | 'info' | 'success';
  title: string;
  message: string;
  timestamp: string;
  severity: 'low' | 'medium' | 'high' | 'critical';
  source: string;
  acknowledged: boolean;
  resolved: boolean;
}

interface SystemStatus {
  overall: 'healthy' | 'warning' | 'critical';
  services: {
    name: string;
    status: 'running' | 'stopped' | 'error';
    uptime: string;
    responseTime: number;
  }[];
  performance: {
    cpu: number;
    memory: number;
    disk: number;
    network: number;
  };
}

interface RealTimeMonitoringProps {
  onAlert?: (alert: MonitoringAlert) => void;
  onMetricUpdate?: (metric: MonitoringMetric) => void;
  onStatusChange?: (status: SystemStatus) => void;
}

const RealTimeMonitoring: React.FC<RealTimeMonitoringProps> = ({
  onAlert,
  onMetricUpdate,
  onStatusChange,
}) => {
  const [metrics, setMetrics] = useState<MonitoringMetric[]>([]);
  const [alerts, setAlerts] = useState<MonitoringAlert[]>([]);
  const [systemStatus, setSystemStatus] = useState<SystemStatus | null>(null);
  const [isConnected, setIsConnected] = useState(false);
  const [autoRefresh, setAutoRefresh] = useState(true);
  const [refreshInterval, setRefreshInterval] = useState(5000);
  const [selectedTab, setSelectedTab] = useState(0);
  const [settingsDialog, setSettingsDialog] = useState(false);
  const [filterSeverity, setFilterSeverity] = useState<string>('all');
  const wsRef = useRef<WebSocket | null>(null);
  const intervalRef = useRef<NodeJS.Timeout | null>(null);

  // 模拟数据
  const mockMetrics: MonitoringMetric[] = [
    {
      id: '1',
      name: '合规检查成功率',
      value: 95.2,
      unit: '%',
      status: 'normal',
      trend: 'up',
      change: 2.1,
      threshold: { warning: 90, critical: 80 },
      lastUpdated: new Date().toISOString(),
      description: '合规检查操作的成功率',
    },
    {
      id: '2',
      name: '平均响应时间',
      value: 1.2,
      unit: 's',
      status: 'normal',
      trend: 'down',
      change: -0.3,
      threshold: { warning: 2, critical: 5 },
      lastUpdated: new Date().toISOString(),
      description: '系统平均响应时间',
    },
    {
      id: '3',
      name: '活跃用户数',
      value: 156,
      unit: '人',
      status: 'normal',
      trend: 'stable',
      change: 0,
      threshold: { warning: 200, critical: 300 },
      lastUpdated: new Date().toISOString(),
      description: '当前在线用户数量',
    },
    {
      id: '4',
      name: '数据存储使用率',
      value: 78.5,
      unit: '%',
      status: 'warning',
      trend: 'up',
      change: 5.2,
      threshold: { warning: 80, critical: 90 },
      lastUpdated: new Date().toISOString(),
      description: '数据库存储空间使用率',
    },
    {
      id: '5',
      name: '错误率',
      value: 0.8,
      unit: '%',
      status: 'normal',
      trend: 'down',
      change: -0.2,
      threshold: { warning: 2, critical: 5 },
      lastUpdated: new Date().toISOString(),
      description: '系统错误发生率',
    },
  ];

  const mockAlerts: MonitoringAlert[] = [
    {
      id: '1',
      type: 'warning',
      title: '数据存储使用率过高',
      message: '数据存储使用率已达到78.5%，接近警告阈值80%',
      timestamp: new Date(Date.now() - 5 * 60 * 1000).toISOString(),
      severity: 'medium',
      source: '存储监控',
      acknowledged: false,
      resolved: false,
    },
    {
      id: '2',
      type: 'info',
      title: '系统维护通知',
      message: '系统将于今晚22:00-23:00进行例行维护',
      timestamp: new Date(Date.now() - 30 * 60 * 1000).toISOString(),
      severity: 'low',
      source: '系统管理',
      acknowledged: true,
      resolved: false,
    },
    {
      id: '3',
      type: 'success',
      title: '备份任务完成',
      message: '每日数据备份任务已成功完成',
      timestamp: new Date(Date.now() - 2 * 60 * 60 * 1000).toISOString(),
      severity: 'low',
      source: '备份服务',
      acknowledged: true,
      resolved: true,
    },
  ];

  const mockSystemStatus: SystemStatus = {
    overall: 'healthy',
    services: [
      { name: 'API服务', status: 'running', uptime: '99.9%', responseTime: 120 },
      { name: '数据库', status: 'running', uptime: '99.8%', responseTime: 45 },
      { name: '文件存储', status: 'running', uptime: '99.7%', responseTime: 80 },
      { name: '监控服务', status: 'running', uptime: '99.9%', responseTime: 25 },
    ],
    performance: {
      cpu: 45.2,
      memory: 67.8,
      disk: 78.5,
      network: 23.1,
    },
  };

  useEffect(() => {
    setMetrics(mockMetrics);
    setAlerts(mockAlerts);
    setSystemStatus(mockSystemStatus);
    setIsConnected(true);

    // 模拟WebSocket连接
    const connectWebSocket = () => {
      // 在实际应用中，这里会连接到真实的WebSocket服务
      console.log('WebSocket连接已建立');
    };

    connectWebSocket();

    // 自动刷新
    if (autoRefresh) {
      intervalRef.current = setInterval(() => {
        refreshData();
      }, refreshInterval);
    }

    return () => {
      if (intervalRef.current) {
        clearInterval(intervalRef.current);
      }
    };
  }, [autoRefresh, refreshInterval]);

  const refreshData = () => {
    // 模拟数据更新
    setMetrics(prev => prev.map(metric => ({
      ...metric,
      value: metric.value + (Math.random() - 0.5) * 2,
      lastUpdated: new Date().toISOString(),
    })));
  };

  const handleTabChange = (event: React.SyntheticEvent, newValue: number) => {
    setSelectedTab(newValue);
  };

  const handleAcknowledgeAlert = (alertId: string) => {
    setAlerts(prev => prev.map(alert => 
      alert.id === alertId ? { ...alert, acknowledged: true } : alert
    ));
  };

  const handleResolveAlert = (alertId: string) => {
    setAlerts(prev => prev.map(alert => 
      alert.id === alertId ? { ...alert, resolved: true } : alert
    ));
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'normal':
      case 'running':
      case 'healthy':
        return 'success';
      case 'warning':
        return 'warning';
      case 'critical':
      case 'error':
      case 'stopped':
        return 'error';
      default:
        return 'default';
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'normal':
      case 'running':
      case 'healthy':
        return <CheckIcon />;
      case 'warning':
        return <WarningIcon />;
      case 'critical':
      case 'error':
      case 'stopped':
        return <ErrorIcon />;
      default:
        return <InfoIcon />;
    }
  };

  const getTrendIcon = (trend: string) => {
    switch (trend) {
      case 'up':
        return <TrendingUpIcon color="error" />;
      case 'down':
        return <TrendingDownIcon color="success" />;
      case 'stable':
        return <TrendingFlatIcon color="info" />;
      default:
        return <TrendingFlatIcon />;
    }
  };

  const getAlertIcon = (type: string) => {
    switch (type) {
      case 'warning':
        return <WarningIcon color="warning" />;
      case 'error':
        return <ErrorIcon color="error" />;
      case 'success':
        return <CheckIcon color="success" />;
      case 'info':
        return <InfoIcon color="info" />;
      default:
        return <InfoIcon />;
    }
  };

  const filteredAlerts = alerts.filter(alert => 
    filterSeverity === 'all' || alert.severity === filterSeverity
  );

  const MetricCard: React.FC<{ metric: MonitoringMetric }> = ({ metric }) => (
    <Card sx={{ height: '100%' }}>
      <CardContent>
        <Box display="flex" justifyContent="space-between" alignItems="center" mb={2}>
          <Typography variant="h6" noWrap>
            {metric.name}
          </Typography>
          <Box display="flex" alignItems="center">
            {getStatusIcon(metric.status)}
            {getTrendIcon(metric.trend)}
          </Box>
        </Box>
        
        <Box display="flex" alignItems="baseline" mb={1}>
          <Typography variant="h4" color="primary">
            {metric.value.toFixed(1)}
          </Typography>
          <Typography variant="h6" color="text.secondary" sx={{ ml: 1 }}>
            {metric.unit}
          </Typography>
        </Box>

        <Box display="flex" alignItems="center" mb={2}>
          <Chip
            label={metric.status}
            color={getStatusColor(metric.status) as any}
            size="small"
            sx={{ mr: 1 }}
          />
          <Typography variant="caption" color="text.secondary">
            变化: {metric.change > 0 ? '+' : ''}{metric.change.toFixed(1)}{metric.unit}
          </Typography>
        </Box>

        <Typography variant="body2" color="text.secondary" mb={2}>
          {metric.description}
        </Typography>

        <Box>
          <Typography variant="caption" color="text.secondary">
            阈值: 警告 {metric.threshold.warning}{metric.unit} | 严重 {metric.threshold.critical}{metric.unit}
          </Typography>
          <LinearProgress
            variant="determinate"
            value={(metric.value / metric.threshold.critical) * 100}
            color={metric.status === 'critical' ? 'error' : metric.status === 'warning' ? 'warning' : 'success'}
            sx={{ mt: 1 }}
          />
        </Box>

        <Typography variant="caption" color="text.secondary" sx={{ mt: 1, display: 'block' }}>
          更新时间: {format(new Date(metric.lastUpdated), 'HH:mm:ss', { locale: zhCN })}
        </Typography>
      </CardContent>
    </Card>
  );

  const AlertItem: React.FC<{ alert: MonitoringAlert }> = ({ alert }) => (
    <ListItem>
      <ListItemIcon>
        {getAlertIcon(alert.type)}
      </ListItemIcon>
      <ListItemText
        primary={
          <Box display="flex" alignItems="center" gap={1}>
            <Typography variant="subtitle1">{alert.title}</Typography>
            <Chip
              label={alert.severity}
              size="small"
              color={alert.severity === 'critical' ? 'error' : alert.severity === 'high' ? 'warning' : 'default'}
            />
            {!alert.acknowledged && (
              <Badge color="error" variant="dot">
                <Chip label="未确认" size="small" color="error" />
              </Badge>
            )}
          </Box>
        }
        secondary={
          <Box>
            <Typography variant="body2" color="text.secondary" paragraph>
              {alert.message}
            </Typography>
            <Box display="flex" justifyContent="space-between" alignItems="center">
              <Typography variant="caption" color="text.secondary">
                来源: {alert.source} | {format(new Date(alert.timestamp), 'MM-dd HH:mm', { locale: zhCN })}
              </Typography>
              <Box>
                {!alert.acknowledged && (
                  <Button
                    size="small"
                    onClick={() => handleAcknowledgeAlert(alert.id)}
                    sx={{ mr: 1 }}
                  >
                    确认
                  </Button>
                )}
                {!alert.resolved && (
                  <Button
                    size="small"
                    variant="outlined"
                    onClick={() => handleResolveAlert(alert.id)}
                  >
                    解决
                  </Button>
                )}
              </Box>
            </Box>
          </Box>
        }
      />
    </ListItem>
  );

  return (
    <Box>
      {/* 头部控制栏 */}
      <Card sx={{ mb: 3 }}>
        <CardContent>
          <Box display="flex" alignItems="center" justifyContent="space-between" mb={2}>
            <Box display="flex" alignItems="center">
              <MonitorIcon sx={{ mr: 1, fontSize: 32 }} />
              <Typography variant="h4">实时监控</Typography>
              <Box ml={2} display="flex" alignItems="center">
                <Box
                  sx={{
                    width: 12,
                    height: 12,
                    borderRadius: '50%',
                    backgroundColor: isConnected ? 'success.main' : 'error.main',
                    mr: 1,
                  }}
                />
                <Typography variant="body2" color="text.secondary">
                  {isConnected ? '已连接' : '连接断开'}
                </Typography>
              </Box>
            </Box>
            <Box display="flex" alignItems="center" gap={2}>
              <FormControlLabel
                control={
                  <Switch
                    checked={autoRefresh}
                    onChange={(e) => setAutoRefresh(e.target.checked)}
                  />
                }
                label="自动刷新"
              />
              <IconButton onClick={refreshData}>
                <RefreshIcon />
              </IconButton>
              <IconButton onClick={() => setSettingsDialog(true)}>
                <SettingsIcon />
              </IconButton>
            </Box>
          </Box>

          <Tabs value={selectedTab} onChange={handleTabChange}>
            <Tab label="系统指标" />
            <Tab label="告警信息" />
            <Tab label="系统状态" />
          </Tabs>
        </CardContent>
      </Card>

      {/* 系统指标标签页 */}
      {selectedTab === 0 && (
        <Grid container spacing={3}>
          {metrics.map((metric) => (
            <Grid item xs={12} sm={6} md={4} lg={3} key={metric.id}>
              <MetricCard metric={metric} />
            </Grid>
          ))}
        </Grid>
      )}

      {/* 告警信息标签页 */}
      {selectedTab === 1 && (
        <Card>
          <CardContent>
            <Box display="flex" justifyContent="space-between" alignItems="center" mb={2}>
              <Typography variant="h6">告警信息</Typography>
              <Box display="flex" alignItems="center" gap={2}>
                <FormControl size="small" sx={{ minWidth: 120 }}>
                  <InputLabel>严重程度</InputLabel>
                  <Select
                    value={filterSeverity}
                    onChange={(e) => setFilterSeverity(e.target.value)}
                  >
                    <MenuItem value="all">全部</MenuItem>
                    <MenuItem value="low">低</MenuItem>
                    <MenuItem value="medium">中</MenuItem>
                    <MenuItem value="high">高</MenuItem>
                    <MenuItem value="critical">严重</MenuItem>
                  </Select>
                </FormControl>
                <Badge badgeContent={filteredAlerts.filter(a => !a.acknowledged).length} color="error">
                  <NotificationsIcon />
                </Badge>
              </Box>
            </Box>
            <List>
              {filteredAlerts.map((alert, index) => (
                <React.Fragment key={alert.id}>
                  <AlertItem alert={alert} />
                  {index < filteredAlerts.length - 1 && <Divider />}
                </React.Fragment>
              ))}
            </List>
          </CardContent>
        </Card>
      )}

      {/* 系统状态标签页 */}
      {selectedTab === 2 && systemStatus && (
        <Grid container spacing={3}>
          <Grid item xs={12} md={6}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  服务状态
                </Typography>
                <List>
                  {systemStatus.services.map((service) => (
                    <ListItem key={service.name}>
                      <ListItemIcon>
                        {getStatusIcon(service.status)}
                      </ListItemIcon>
                      <ListItemText
                        primary={service.name}
                        secondary={
                          <Box>
                            <Typography variant="body2" color="text.secondary">
                              状态: {service.status} | 运行时间: {service.uptime}
                            </Typography>
                            <Typography variant="caption" color="text.secondary">
                              响应时间: {service.responseTime}ms
                            </Typography>
                          </Box>
                        }
                      />
                    </ListItem>
                  ))}
                </List>
              </CardContent>
            </Card>
          </Grid>
          <Grid item xs={12} md={6}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  性能指标
                </Typography>
                <Box>
                  <Box display="flex" justifyContent="space-between" alignItems="center" mb={1}>
                    <Typography variant="body2">CPU使用率</Typography>
                    <Typography variant="body2">{systemStatus.performance.cpu}%</Typography>
                  </Box>
                  <LinearProgress
                    variant="determinate"
                    value={systemStatus.performance.cpu}
                    color={systemStatus.performance.cpu > 80 ? 'error' : systemStatus.performance.cpu > 60 ? 'warning' : 'success'}
                    sx={{ mb: 2 }}
                  />

                  <Box display="flex" justifyContent="space-between" alignItems="center" mb={1}>
                    <Typography variant="body2">内存使用率</Typography>
                    <Typography variant="body2">{systemStatus.performance.memory}%</Typography>
                  </Box>
                  <LinearProgress
                    variant="determinate"
                    value={systemStatus.performance.memory}
                    color={systemStatus.performance.memory > 80 ? 'error' : systemStatus.performance.memory > 60 ? 'warning' : 'success'}
                    sx={{ mb: 2 }}
                  />

                  <Box display="flex" justifyContent="space-between" alignItems="center" mb={1}>
                    <Typography variant="body2">磁盘使用率</Typography>
                    <Typography variant="body2">{systemStatus.performance.disk}%</Typography>
                  </Box>
                  <LinearProgress
                    variant="determinate"
                    value={systemStatus.performance.disk}
                    color={systemStatus.performance.disk > 80 ? 'error' : systemStatus.performance.disk > 60 ? 'warning' : 'success'}
                    sx={{ mb: 2 }}
                  />

                  <Box display="flex" justifyContent="space-between" alignItems="center" mb={1}>
                    <Typography variant="body2">网络使用率</Typography>
                    <Typography variant="body2">{systemStatus.performance.network}%</Typography>
                  </Box>
                  <LinearProgress
                    variant="determinate"
                    value={systemStatus.performance.network}
                    color={systemStatus.performance.network > 80 ? 'error' : systemStatus.performance.network > 60 ? 'warning' : 'success'}
                  />
                </Box>
              </CardContent>
            </Card>
          </Grid>
        </Grid>
      )}

      {/* 设置对话框 */}
      <Dialog
        open={settingsDialog}
        onClose={() => setSettingsDialog(false)}
        maxWidth="sm"
        fullWidth
      >
        <DialogTitle>监控设置</DialogTitle>
        <DialogContent>
          <Box>
            <Typography variant="h6" gutterBottom>
              刷新设置
            </Typography>
            <Box display="flex" alignItems="center" gap={2}>
              <Typography variant="body2">刷新间隔:</Typography>
              <Slider
                value={refreshInterval}
                onChange={(e, value) => setRefreshInterval(value as number)}
                min={1000}
                max={30000}
                step={1000}
                marks={[
                  { value: 1000, label: '1s' },
                  { value: 5000, label: '5s' },
                  { value: 10000, label: '10s' },
                  { value: 30000, label: '30s' },
                ]}
                sx={{ width: 200 }}
              />
              <Typography variant="body2">{refreshInterval / 1000}秒</Typography>
            </Box>
          </Box>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setSettingsDialog(false)}>
            取消
          </Button>
          <Button variant="contained" onClick={() => setSettingsDialog(false)}>
            保存
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
};

export default RealTimeMonitoring;
