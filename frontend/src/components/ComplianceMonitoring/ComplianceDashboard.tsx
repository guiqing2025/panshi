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
  FormControlLabel,
  Checkbox,
  Tabs,
  Tab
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
  Shield as ShieldIcon,
  Security as SecurityIcon,
  Assignment as AssignmentIcon,
  BugReport as BugReportIcon,
  Dashboard as DashboardIcon
} from '@mui/icons-material';

interface DashboardMetric {
  id: string;
  title: string;
  value: number;
  unit: string;
  change: number;
  trend: 'up' | 'down' | 'stable';
  status: 'good' | 'warning' | 'critical';
  description: string;
  target?: number;
  threshold?: {
    warning: number;
    critical: number;
  };
}

interface ComplianceStatus {
  overall: 'compliant' | 'partial' | 'non-compliant';
  score: number;
  totalChecks: number;
  passedChecks: number;
  failedChecks: number;
  pendingChecks: number;
  lastUpdated: string;
  nextReview: string;
}

interface RiskSummary {
  total: number;
  critical: number;
  high: number;
  medium: number;
  low: number;
  resolved: number;
  active: number;
  trend: 'up' | 'down' | 'stable';
}

interface RecentActivity {
  id: string;
  type: 'compliance' | 'risk' | 'audit' | 'system';
  title: string;
  description: string;
  timestamp: string;
  user: string;
  status: 'success' | 'warning' | 'error' | 'info';
}

interface ComplianceDashboardProps {
  onRefresh?: () => void;
  onExport?: () => void;
  onSettings?: () => void;
}

const ComplianceDashboard: React.FC<ComplianceDashboardProps> = ({
  onRefresh,
  onExport,
  onSettings,
}) => {
  const [metrics, setMetrics] = useState<DashboardMetric[]>([]);
  const [complianceStatus, setComplianceStatus] = useState<ComplianceStatus | null>(null);
  const [riskSummary, setRiskSummary] = useState<RiskSummary | null>(null);
  const [recentActivity, setRecentActivity] = useState<RecentActivity[]>([]);
  const [loading, setLoading] = useState(false);
  const [selectedTab, setSelectedTab] = useState(0);
  const [timeRange, setTimeRange] = useState('7d');
  const [autoRefresh, setAutoRefresh] = useState(true);

  // 模拟数据
  const mockMetrics: DashboardMetric[] = [
    {
      id: '1',
      title: '合规性评分',
      value: 87.5,
      unit: '%',
      change: 2.3,
      trend: 'up',
      status: 'good',
      description: '整体合规性评分',
      target: 90,
      threshold: { warning: 80, critical: 70 },
    },
    {
      id: '2',
      title: '风险数量',
      value: 23,
      unit: '个',
      change: -5,
      trend: 'down',
      status: 'warning',
      description: '当前活跃风险数量',
      threshold: { warning: 20, critical: 30 },
    },
    {
      id: '3',
      title: '检查完成率',
      value: 94.2,
      unit: '%',
      change: 1.8,
      trend: 'up',
      status: 'good',
      description: '合规检查完成率',
      target: 95,
      threshold: { warning: 90, critical: 85 },
    },
    {
      id: '4',
      title: '平均响应时间',
      value: 1.2,
      unit: 's',
      change: -0.3,
      trend: 'down',
      status: 'good',
      description: '系统平均响应时间',
      threshold: { warning: 2, critical: 5 },
    },
    {
      id: '5',
      title: '用户满意度',
      value: 4.6,
      unit: '/5',
      change: 0.2,
      trend: 'up',
      status: 'good',
      description: '用户满意度评分',
      target: 4.5,
      threshold: { warning: 4.0, critical: 3.5 },
    },
    {
      id: '6',
      title: '数据完整性',
      value: 99.8,
      unit: '%',
      change: 0.1,
      trend: 'up',
      status: 'good',
      description: '数据完整性检查通过率',
      target: 99.5,
      threshold: { warning: 99.0, critical: 98.0 },
    },
  ];

  const mockComplianceStatus: ComplianceStatus = {
    overall: 'partial',
    score: 87.5,
    totalChecks: 156,
    passedChecks: 136,
    failedChecks: 15,
    pendingChecks: 5,
    lastUpdated: '2024-01-22T14:30:00Z',
    nextReview: '2024-01-29T09:00:00Z',
  };

  const mockRiskSummary: RiskSummary = {
    total: 23,
    critical: 2,
    high: 5,
    medium: 8,
    low: 8,
    resolved: 12,
    active: 11,
    trend: 'down',
  };

  const mockRecentActivity: RecentActivity[] = [
    {
      id: '1',
      type: 'compliance',
      title: 'GDPR合规检查完成',
      description: '完成了最新的GDPR合规性检查，发现3个需要改进的地方',
      timestamp: '2024-01-22T14:30:00Z',
      user: '张三',
      status: 'warning',
    },
    {
      id: '2',
      type: 'risk',
      title: '高风险告警已解决',
      description: '数据泄露风险告警已成功解决，相关安全措施已实施',
      timestamp: '2024-01-22T13:15:00Z',
      user: '李四',
      status: 'success',
    },
    {
      id: '3',
      type: 'audit',
      title: '内部审计报告生成',
      description: '2024年第一季度内部审计报告已生成并发送给管理层',
      timestamp: '2024-01-22T11:45:00Z',
      user: '王五',
      status: 'info',
    },
    {
      id: '4',
      type: 'system',
      title: '系统性能优化',
      description: '完成了系统性能优化，响应时间提升了15%',
      timestamp: '2024-01-22T10:20:00Z',
      user: '赵六',
      status: 'success',
    },
    {
      id: '5',
      type: 'compliance',
      title: '合规培训完成',
      description: '完成了新员工合规培训，参与人数：25人',
      timestamp: '2024-01-22T09:00:00Z',
      user: '钱七',
      status: 'info',
    },
  ];

  useEffect(() => {
    setMetrics(mockMetrics);
    setComplianceStatus(mockComplianceStatus);
    setRiskSummary(mockRiskSummary);
    setRecentActivity(mockRecentActivity);
  }, []);

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'good':
      case 'success':
      case 'compliant':
        return 'success';
      case 'warning':
      case 'partial':
        return 'warning';
      case 'critical':
      case 'error':
      case 'non-compliant':
        return 'error';
      default:
        return 'default';
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'good':
      case 'success':
      case 'compliant':
        return <CheckIcon color="success" />;
      case 'warning':
      case 'partial':
        return <WarningIcon color="warning" />;
      case 'critical':
      case 'error':
      case 'non-compliant':
        return <ErrorIcon color="error" />;
      default:
        return <InfoIcon color="info" />;
    }
  };

  const getTrendIcon = (trend: string) => {
    switch (trend) {
      case 'up':
        return <TrendingUpIcon color="success" />;
      case 'down':
        return <TrendingDownIcon color="error" />;
      case 'stable':
        return <TrendingFlatIcon color="info" />;
      default:
        return <TrendingFlatIcon />;
    }
  };

  const getActivityIcon = (type: string) => {
    switch (type) {
      case 'compliance':
        return <ShieldIcon color="primary" />;
      case 'risk':
        return <SecurityIcon color="error" />;
      case 'audit':
        return <AssignmentIcon color="info" />;
      case 'system':
        return <BugReportIcon color="inherit" />;
      default:
        return <InfoIcon />;
    }
  };

  const MetricCard: React.FC<{ metric: DashboardMetric }> = ({ metric }) => (
    <Card sx={{ height: '100%' }}>
      <CardContent>
        <Box display="flex" justifyContent="space-between" alignItems="center" mb={2}>
          <Typography variant="h6" noWrap>
            {metric.title}
          </Typography>
          <Box display="flex" alignItems="center">
            {getStatusIcon(metric.status)}
            {getTrendIcon(metric.trend)}
          </Box>
        </Box>
        
        <Box display="flex" alignItems="baseline" mb={1}>
          <Typography variant="h4" color="primary">
            {metric.value.toFixed(metric.unit === '%' ? 1 : 0)}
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

        {metric.threshold && (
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
        )}
      </CardContent>
    </Card>
  );

  const ComplianceStatusCard: React.FC<{ status: ComplianceStatus }> = ({ status }) => (
    <Card>
      <CardContent>
        <Box display="flex" alignItems="center" mb={2}>
          <ShieldIcon sx={{ mr: 1, fontSize: 32 }} />
          <Typography variant="h5">合规状态</Typography>
        </Box>
        
        <Box display="flex" alignItems="center" mb={2}>
          <Typography variant="h3" color="primary" sx={{ mr: 2 }}>
            {status.score}%
          </Typography>
          <Box>
            <Chip
              label={status.overall === 'compliant' ? '合规' : status.overall === 'partial' ? '部分合规' : '不合规'}
              color={getStatusColor(status.overall) as any}
              size="small"
            />
          </Box>
        </Box>

        <Grid container spacing={2} mb={2}>
          <Grid item xs={6}>
            <Typography variant="body2" color="text.secondary">
              总检查数
            </Typography>
            <Typography variant="h6">
              {status.totalChecks}
            </Typography>
          </Grid>
          <Grid item xs={6}>
            <Typography variant="body2" color="text.secondary">
              通过检查
            </Typography>
            <Typography variant="h6" color="success.main">
              {status.passedChecks}
            </Typography>
          </Grid>
          <Grid item xs={6}>
            <Typography variant="body2" color="text.secondary">
              失败检查
            </Typography>
            <Typography variant="h6" color="error.main">
              {status.failedChecks}
            </Typography>
          </Grid>
          <Grid item xs={6}>
            <Typography variant="body2" color="text.secondary">
              待检查
            </Typography>
            <Typography variant="h6" color="warning.main">
              {status.pendingChecks}
            </Typography>
          </Grid>
        </Grid>

        <Divider sx={{ my: 2 }} />

        <Box>
          <Typography variant="body2" color="text.secondary">
            最后更新: {format(new Date(status.lastUpdated), 'MM-dd HH:mm', { locale: zhCN })}
          </Typography>
          <Typography variant="body2" color="text.secondary">
            下次审查: {format(new Date(status.nextReview), 'MM-dd HH:mm', { locale: zhCN })}
          </Typography>
        </Box>
      </CardContent>
    </Card>
  );

  const RiskSummaryCard: React.FC<{ summary: RiskSummary }> = ({ summary }) => (
    <Card>
      <CardContent>
        <Box display="flex" alignItems="center" mb={2}>
          <SecurityIcon sx={{ mr: 1, fontSize: 32 }} />
          <Typography variant="h5">风险概览</Typography>
        </Box>
        
        <Box display="flex" alignItems="center" mb={2}>
          <Typography variant="h3" color="primary" sx={{ mr: 2 }}>
            {summary.total}
          </Typography>
          <Box>
            <Typography variant="body2" color="text.secondary">
              总风险数
            </Typography>
            <Box display="flex" alignItems="center">
              {getTrendIcon(summary.trend)}
              <Typography variant="caption" color="text.secondary" sx={{ ml: 1 }}>
                {summary.trend === 'up' ? '上升' : summary.trend === 'down' ? '下降' : '稳定'}
              </Typography>
            </Box>
          </Box>
        </Box>

        <Grid container spacing={2} mb={2}>
          <Grid item xs={6}>
            <Typography variant="body2" color="text.secondary">
              严重风险
            </Typography>
            <Typography variant="h6" color="error.main">
              {summary.critical}
            </Typography>
          </Grid>
          <Grid item xs={6}>
            <Typography variant="body2" color="text.secondary">
              高风险
            </Typography>
            <Typography variant="h6" color="warning.main">
              {summary.high}
            </Typography>
          </Grid>
          <Grid item xs={6}>
            <Typography variant="body2" color="text.secondary">
              中风险
            </Typography>
            <Typography variant="h6" color="info.main">
              {summary.medium}
            </Typography>
          </Grid>
          <Grid item xs={6}>
            <Typography variant="body2" color="text.secondary">
              低风险
            </Typography>
            <Typography variant="h6" color="success.main">
              {summary.low}
            </Typography>
          </Grid>
        </Grid>

        <Divider sx={{ my: 2 }} />

        <Box display="flex" justifyContent="space-between">
          <Box>
            <Typography variant="body2" color="text.secondary">
              活跃风险
            </Typography>
            <Typography variant="h6" color="error.main">
              {summary.active}
            </Typography>
          </Box>
          <Box>
            <Typography variant="body2" color="text.secondary">
              已解决
            </Typography>
            <Typography variant="h6" color="success.main">
              {summary.resolved}
            </Typography>
          </Box>
        </Box>
      </CardContent>
    </Card>
  );

  const ActivityItem: React.FC<{ activity: RecentActivity }> = ({ activity }) => (
    <ListItem>
      <ListItemIcon>
        {getActivityIcon(activity.type)}
      </ListItemIcon>
      <ListItemText
        primary={
          <Box display="flex" alignItems="center" gap={1}>
            <Typography variant="subtitle1">{activity.title}</Typography>
            <Chip
              label={activity.status}
              size="small"
              color={getStatusColor(activity.status) as any}
            />
          </Box>
        }
        secondary={
          <Box component="div">
            <Typography variant="body2" color="text.secondary" paragraph>
              {activity.description}
            </Typography>
            <Box component="div" display="flex" justifyContent="space-between" alignItems="center">
              <Typography variant="caption" color="text.secondary">
                {activity.user} | {format(new Date(activity.timestamp), 'MM-dd HH:mm', { locale: zhCN })}
              </Typography>
            </Box>
          </Box>
        }
      />
    </ListItem>
  );

  const tabs = [
    { label: '概览', value: 'overview' },
    { label: '合规性', value: 'compliance' },
    { label: '风险', value: 'risk' },
    { label: '活动', value: 'activity' },
  ];

  return (
    <Box>
      {/* 头部控制栏 */}
      <Card sx={{ mb: 3 }}>
        <CardContent>
          <Box display="flex" alignItems="center" justifyContent="space-between" mb={2}>
            <Box display="flex" alignItems="center">
              <DashboardIcon sx={{ mr: 1, fontSize: 32 }} />
              <Typography variant="h4">合规监控仪表板</Typography>
            </Box>
            <Box display="flex" alignItems="center" gap={2}>
              <FormControl size="small" sx={{ minWidth: 120 }}>
                <InputLabel>时间范围</InputLabel>
                <Select
                  value={timeRange}
                  onChange={(e) => setTimeRange(e.target.value)}
                >
                  <MenuItem value="1d">今天</MenuItem>
                  <MenuItem value="7d">最近7天</MenuItem>
                  <MenuItem value="30d">最近30天</MenuItem>
                  <MenuItem value="90d">最近90天</MenuItem>
                </Select>
              </FormControl>
              <FormControlLabel
                control={
                  <Checkbox
                    checked={autoRefresh}
                    onChange={(e) => setAutoRefresh(e.target.checked)}
                  />
                }
                label="自动刷新"
              />
              <IconButton onClick={onRefresh}>
                <RefreshIcon />
              </IconButton>
              <IconButton onClick={onExport}>
                <GetAppIcon />
              </IconButton>
              <IconButton onClick={onSettings}>
                <SettingsIcon />
              </IconButton>
            </Box>
          </Box>

          <Tabs value={selectedTab} onChange={(e, newValue) => setSelectedTab(newValue)}>
            {tabs.map((tab) => (
              <Tab key={tab.value} label={tab.label} />
            ))}
          </Tabs>
        </CardContent>
      </Card>

      {/* 概览标签页 */}
      {selectedTab === 0 && (
        <Box>
          {/* 关键指标 */}
          <Grid container spacing={3} sx={{ mb: 3 }}>
            {metrics.map((metric) => (
              <Grid item xs={12} sm={6} md={4} lg={2} key={metric.id}>
                <MetricCard metric={metric} />
              </Grid>
            ))}
          </Grid>

          {/* 合规状态和风险概览 */}
          <Grid container spacing={3} sx={{ mb: 3 }}>
            <Grid item xs={12} md={6}>
              {complianceStatus && <ComplianceStatusCard status={complianceStatus} />}
            </Grid>
            <Grid item xs={12} md={6}>
              {riskSummary && <RiskSummaryCard summary={riskSummary} />}
            </Grid>
          </Grid>

          {/* 最近活动 */}
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                最近活动
              </Typography>
              <List>
                {recentActivity.map((activity, index) => (
                  <React.Fragment key={activity.id}>
                    <ActivityItem activity={activity} />
                    {index < recentActivity.length - 1 && <Divider />}
                  </React.Fragment>
                ))}
              </List>
            </CardContent>
          </Card>
        </Box>
      )}

      {/* 合规性标签页 */}
      {selectedTab === 1 && (
        <Box>
          <Grid container spacing={3}>
            <Grid item xs={12} md={6}>
              {complianceStatus && <ComplianceStatusCard status={complianceStatus} />}
            </Grid>
            <Grid item xs={12} md={6}>
              <Card>
                <CardContent>
                  <Typography variant="h6" gutterBottom>
                    合规检查进度
                  </Typography>
                  <Box>
                    <Box display="flex" justifyContent="space-between" alignItems="center" mb={1}>
                      <Typography variant="body2">通过检查</Typography>
                      <Typography variant="body2">
                        {complianceStatus?.passedChecks}/{complianceStatus?.totalChecks}
                      </Typography>
                    </Box>
                    <LinearProgress
                      variant="determinate"
                      value={(complianceStatus?.passedChecks || 0) / (complianceStatus?.totalChecks || 1) * 100}
                      color="success"
                      sx={{ mb: 2 }}
                    />
                    
                    <Box display="flex" justifyContent="space-between" alignItems="center" mb={1}>
                      <Typography variant="body2">失败检查</Typography>
                      <Typography variant="body2">
                        {complianceStatus?.failedChecks}/{complianceStatus?.totalChecks}
                      </Typography>
                    </Box>
                    <LinearProgress
                      variant="determinate"
                      value={(complianceStatus?.failedChecks || 0) / (complianceStatus?.totalChecks || 1) * 100}
                      color="error"
                      sx={{ mb: 2 }}
                    />
                    
                    <Box display="flex" justifyContent="space-between" alignItems="center" mb={1}>
                      <Typography variant="body2">待检查</Typography>
                      <Typography variant="body2">
                        {complianceStatus?.pendingChecks}/{complianceStatus?.totalChecks}
                      </Typography>
                    </Box>
                    <LinearProgress
                      variant="determinate"
                      value={(complianceStatus?.pendingChecks || 0) / (complianceStatus?.totalChecks || 1) * 100}
                      color="warning"
                    />
                  </Box>
                </CardContent>
              </Card>
            </Grid>
          </Grid>
        </Box>
      )}

      {/* 风险标签页 */}
      {selectedTab === 2 && (
        <Box>
          <Grid container spacing={3}>
            <Grid item xs={12} md={6}>
              {riskSummary && <RiskSummaryCard summary={riskSummary} />}
            </Grid>
            <Grid item xs={12} md={6}>
              <Card>
                <CardContent>
                  <Typography variant="h6" gutterBottom>
                    风险分布
                  </Typography>
                  <Box>
                    <Box display="flex" justifyContent="space-between" alignItems="center" mb={1}>
                      <Typography variant="body2">严重风险</Typography>
                      <Typography variant="body2">{riskSummary?.critical}</Typography>
                    </Box>
                    <LinearProgress
                      variant="determinate"
                      value={(riskSummary?.critical || 0) / (riskSummary?.total || 1) * 100}
                      color="error"
                      sx={{ mb: 2 }}
                    />
                    
                    <Box display="flex" justifyContent="space-between" alignItems="center" mb={1}>
                      <Typography variant="body2">高风险</Typography>
                      <Typography variant="body2">{riskSummary?.high}</Typography>
                    </Box>
                    <LinearProgress
                      variant="determinate"
                      value={(riskSummary?.high || 0) / (riskSummary?.total || 1) * 100}
                      color="warning"
                      sx={{ mb: 2 }}
                    />
                    
                    <Box display="flex" justifyContent="space-between" alignItems="center" mb={1}>
                      <Typography variant="body2">中风险</Typography>
                      <Typography variant="body2">{riskSummary?.medium}</Typography>
                    </Box>
                    <LinearProgress
                      variant="determinate"
                      value={(riskSummary?.medium || 0) / (riskSummary?.total || 1) * 100}
                      color="info"
                      sx={{ mb: 2 }}
                    />
                    
                    <Box display="flex" justifyContent="space-between" alignItems="center" mb={1}>
                      <Typography variant="body2">低风险</Typography>
                      <Typography variant="body2">{riskSummary?.low}</Typography>
                    </Box>
                    <LinearProgress
                      variant="determinate"
                      value={(riskSummary?.low || 0) / (riskSummary?.total || 1) * 100}
                      color="success"
                    />
                  </Box>
                </CardContent>
              </Card>
            </Grid>
          </Grid>
        </Box>
      )}

      {/* 活动标签页 */}
      {selectedTab === 3 && (
        <Card>
          <CardContent>
            <Typography variant="h6" gutterBottom>
              系统活动
            </Typography>
            <List>
              {recentActivity.map((activity, index) => (
                <React.Fragment key={activity.id}>
                  <ActivityItem activity={activity} />
                  {index < recentActivity.length - 1 && <Divider />}
                </React.Fragment>
              ))}
            </List>
          </CardContent>
        </Card>
      )}
    </Box>
  );
};

export default ComplianceDashboard;
