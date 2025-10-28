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
  Avatar,
  Badge
} from '@mui/material';
import {
  Error as ErrorIcon,
  Warning as WarningIcon,
  Info as InfoIcon,
  Check as CheckIcon,
  Security as SecurityIcon,
  Refresh as RefreshIcon,
  GetApp as GetAppIcon,
  Settings as SettingsIcon,
  Add as AddIcon,
  Delete as DeleteIcon,
  Visibility as VisibilityIcon,
  Edit as EditIcon,
  Save as SaveIcon,
  Cancel as CancelIcon,
  Shield as ShieldIcon,
  BugReport as BugReportIcon,
  Assignment as AssignmentIcon,
  Person as PersonIcon,
  Schedule as ScheduleIcon,
  Notifications as NotificationsIcon,
  FilterList as FilterIcon,
  Sort as SortIcon,
  Search as SearchIcon
} from '@mui/icons-material';

interface RiskAlert {
  id: string;
  title: string;
  description: string;
  type: 'security' | 'compliance' | 'performance' | 'data' | 'system';
  severity: 'low' | 'medium' | 'high' | 'critical';
  status: 'active' | 'acknowledged' | 'investigating' | 'resolved' | 'false_positive';
  priority: 'low' | 'medium' | 'high' | 'urgent';
  source: string;
  category: string;
  tags: string[];
  createdAt: string;
  updatedAt: string;
  assignedTo?: {
    id: string;
    name: string;
    avatar?: string;
  };
  dueDate?: string;
  resolution?: {
    description: string;
    resolvedBy: string;
    resolvedAt: string;
  };
  impact: {
    level: 'low' | 'medium' | 'high' | 'critical';
    description: string;
    affectedSystems: string[];
    estimatedCost?: number;
  };
  evidence: {
    type: 'log' | 'screenshot' | 'file' | 'data';
    name: string;
    url: string;
    size?: number;
  }[];
  relatedAlerts: string[];
  escalationLevel: number;
  autoResolved: boolean;
}

interface RiskAlertsProps {
  alerts?: RiskAlert[];
  onAcknowledge?: (alert: RiskAlert) => void;
  onResolve?: (alert: RiskAlert) => void;
  onAssign?: (alert: RiskAlert, assignee: string) => void;
  onEscalate?: (alert: RiskAlert) => void;
  onFilter?: (filters: any) => void;
}

const RiskAlerts: React.FC<RiskAlertsProps> = ({
  alerts = [],
  onAcknowledge,
  onResolve,
  onAssign,
  onEscalate,
  onFilter,
}) => {
  const [filteredAlerts, setFilteredAlerts] = useState<RiskAlert[]>(alerts);
  const [searchTerm, setSearchTerm] = useState('');
  const [filterSeverity, setFilterSeverity] = useState<string>('all');
  const [filterStatus, setFilterStatus] = useState<string>('all');
  const [filterType, setFilterType] = useState<string>('all');
  const [sortBy, setSortBy] = useState<string>('createdAt');
  const [sortOrder, setSortOrder] = useState<'asc' | 'desc'>('desc');
  const [selectedTab, setSelectedTab] = useState(0);
  const [selectedAlert, setSelectedAlert] = useState<RiskAlert | null>(null);
  const [detailDialog, setDetailDialog] = useState(false);
  const [assignDialog, setAssignDialog] = useState(false);
  const [bulkActions, setBulkActions] = useState<string[]>([]);
  const [loading, setLoading] = useState(false);

  // 模拟数据
  const mockAlerts: RiskAlert[] = [
    {
      id: '1',
      title: '数据泄露风险检测',
      description: '检测到敏感数据可能被未授权访问，需要立即调查',
      type: 'security',
      severity: 'critical',
      status: 'active',
      priority: 'urgent',
      source: '数据安全监控',
      category: '数据泄露',
      tags: ['PII', '数据安全', 'GDPR'],
      createdAt: '2024-01-22T10:30:00Z',
      updatedAt: '2024-01-22T10:30:00Z',
      assignedTo: {
        id: 'user1',
        name: '张三',
        avatar: '/avatars/user1.jpg',
      },
      dueDate: '2024-01-23T18:00:00Z',
      impact: {
        level: 'critical',
        description: '可能影响1000+用户个人数据',
        affectedSystems: ['用户数据库', 'API服务'],
        estimatedCost: 50000,
      },
      evidence: [
        { type: 'log', name: 'access_log.txt', url: '/logs/access_log.txt', size: 1024 },
        { type: 'screenshot', name: 'suspicious_activity.png', url: '/screenshots/activity.png', size: 2048 },
      ],
      relatedAlerts: ['2', '3'],
      escalationLevel: 2,
      autoResolved: false,
    },
    {
      id: '2',
      title: '合规性检查失败',
      description: 'GDPR合规性检查发现3个违规项，需要立即修复',
      type: 'compliance',
      severity: 'high',
      status: 'investigating',
      priority: 'high',
      source: '合规检查系统',
      category: 'GDPR违规',
      tags: ['GDPR', '合规性', '数据保护'],
      createdAt: '2024-01-22T09:15:00Z',
      updatedAt: '2024-01-22T11:45:00Z',
      assignedTo: {
        id: 'user2',
        name: '李四',
      },
      dueDate: '2024-01-24T17:00:00Z',
      impact: {
        level: 'high',
        description: '可能面临监管罚款',
        affectedSystems: ['数据处理系统'],
        estimatedCost: 100000,
      },
      evidence: [
        { type: 'data', name: 'compliance_report.json', url: '/reports/compliance.json', size: 512 },
      ],
      relatedAlerts: ['1'],
      escalationLevel: 1,
      autoResolved: false,
    },
    {
      id: '3',
      title: '系统性能异常',
      description: 'API响应时间超过阈值，可能影响用户体验',
      type: 'performance',
      severity: 'medium',
      status: 'acknowledged',
      priority: 'medium',
      source: '性能监控',
      category: '性能问题',
      tags: ['性能', 'API', '用户体验'],
      createdAt: '2024-01-22T08:00:00Z',
      updatedAt: '2024-01-22T12:00:00Z',
      impact: {
        level: 'medium',
        description: '可能影响用户满意度',
        affectedSystems: ['API网关', '数据库'],
      },
      evidence: [
        { type: 'log', name: 'performance_log.txt', url: '/logs/performance.txt', size: 2048 },
      ],
      relatedAlerts: [],
      escalationLevel: 0,
      autoResolved: false,
    },
    {
      id: '4',
      title: '数据完整性检查失败',
      description: '数据备份完整性检查失败，需要重新备份',
      type: 'data',
      severity: 'high',
      status: 'resolved',
      priority: 'high',
      source: '备份系统',
      category: '数据备份',
      tags: ['数据备份', '完整性', '恢复'],
      createdAt: '2024-01-21T16:30:00Z',
      updatedAt: '2024-01-22T14:00:00Z',
      resolution: {
        description: '重新执行备份任务，数据完整性已恢复',
        resolvedBy: '王五',
        resolvedAt: '2024-01-22T14:00:00Z',
      },
      impact: {
        level: 'high',
        description: '可能影响数据恢复能力',
        affectedSystems: ['备份系统'],
      },
      evidence: [
        { type: 'log', name: 'backup_log.txt', url: '/logs/backup.txt', size: 1024 },
      ],
      relatedAlerts: [],
      escalationLevel: 0,
      autoResolved: true,
    },
  ];

  useEffect(() => {
    setFilteredAlerts(mockAlerts);
  }, []);

  useEffect(() => {
    let filtered = [...alerts];

    // 搜索过滤
    if (searchTerm) {
      filtered = filtered.filter(
        (alert) =>
          alert.title.toLowerCase().includes(searchTerm.toLowerCase()) ||
          alert.description.toLowerCase().includes(searchTerm.toLowerCase()) ||
          alert.tags.some((tag) => tag.toLowerCase().includes(searchTerm.toLowerCase()))
      );
    }

    // 严重程度过滤
    if (filterSeverity !== 'all') {
      filtered = filtered.filter((alert) => alert.severity === filterSeverity);
    }

    // 状态过滤
    if (filterStatus !== 'all') {
      filtered = filtered.filter((alert) => alert.status === filterStatus);
    }

    // 类型过滤
    if (filterType !== 'all') {
      filtered = filtered.filter((alert) => alert.type === filterType);
    }

    // 排序
    filtered.sort((a, b) => {
      let aValue: any = a[sortBy as keyof RiskAlert];
      let bValue: any = b[sortBy as keyof RiskAlert];

      if (sortBy === 'assignedTo') {
        aValue = a.assignedTo?.name || '';
        bValue = b.assignedTo?.name || '';
      }

      if (typeof aValue === 'string' && typeof bValue === 'string') {
        return sortOrder === 'asc'
          ? aValue.localeCompare(bValue)
          : bValue.localeCompare(aValue);
      }

      if (typeof aValue === 'number' && typeof bValue === 'number') {
        return sortOrder === 'asc' ? aValue - bValue : bValue - aValue;
      }

      return 0;
    });

    setFilteredAlerts(filtered);
  }, [alerts, searchTerm, filterSeverity, filterStatus, filterType, sortBy, sortOrder]);

  const handleAcknowledge = (alert: RiskAlert) => {
    if (onAcknowledge) {
      onAcknowledge(alert);
    }
  };

  const handleResolve = (alert: RiskAlert) => {
    if (onResolve) {
      onResolve(alert);
    }
  };

  const handleAssign = (alert: RiskAlert, assignee: string) => {
    if (onAssign) {
      onAssign(alert, assignee);
    }
  };

  const handleEscalate = (alert: RiskAlert) => {
    if (onEscalate) {
      onEscalate(alert);
    }
  };

  const handleViewDetails = (alert: RiskAlert) => {
    setSelectedAlert(alert);
    setDetailDialog(true);
  };

  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case 'critical':
        return 'error';
      case 'high':
        return 'warning';
      case 'medium':
        return 'info';
      case 'low':
        return 'success';
      default:
        return 'default';
    }
  };

  const getSeverityIcon = (severity: string) => {
    switch (severity) {
      case 'critical':
        return <ErrorIcon color="error" />;
      case 'high':
        return <WarningIcon color="warning" />;
      case 'medium':
        return <InfoIcon color="info" />;
      case 'low':
        return <CheckIcon color="success" />;
      default:
        return <InfoIcon />;
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'active':
        return 'error';
      case 'acknowledged':
        return 'warning';
      case 'investigating':
        return 'info';
      case 'resolved':
        return 'success';
      case 'false_positive':
        return 'default';
      default:
        return 'default';
    }
  };

  const getStatusText = (status: string) => {
    switch (status) {
      case 'active':
        return '活跃';
      case 'acknowledged':
        return '已确认';
      case 'investigating':
        return '调查中';
      case 'resolved':
        return '已解决';
      case 'false_positive':
        return '误报';
      default:
        return status;
    }
  };

  const getTypeIcon = (type: string) => {
    switch (type) {
      case 'security':
        return <SecurityIcon color="error" />;
      case 'compliance':
        return <ShieldIcon color="warning" />;
      case 'performance':
        return <BugReportIcon color="info" />;
      case 'data':
        return <AssignmentIcon color="primary" />;
      case 'system':
        return <InfoIcon color="inherit" />;
      default:
        return <InfoIcon />;
    }
  };

  const getTypeText = (type: string) => {
    switch (type) {
      case 'security':
        return '安全风险';
      case 'compliance':
        return '合规风险';
      case 'performance':
        return '性能风险';
      case 'data':
        return '数据风险';
      case 'system':
        return '系统风险';
      default:
        return type;
    }
  };

  const AlertCard: React.FC<{ alert: RiskAlert }> = ({ alert }) => (
    <Card sx={{ mb: 2 }}>
      <CardContent>
        <Box display="flex" justifyContent="space-between" alignItems="flex-start" mb={2}>
          <Box display="flex" alignItems="center" flex={1}>
            {getSeverityIcon(alert.severity)}
            <Box ml={1}>
              <Typography variant="h6">{alert.title}</Typography>
              <Typography variant="body2" color="text.secondary">
                {getTypeText(alert.type)} | {alert.source}
              </Typography>
            </Box>
          </Box>
          <Box display="flex" alignItems="center" gap={1}>
            <Chip
              label={alert.severity}
              color={getSeverityColor(alert.severity) as any}
              size="small"
            />
            <Chip
              label={getStatusText(alert.status)}
              color={getStatusColor(alert.status) as any}
              size="small"
            />
            <IconButton size="small" onClick={() => handleViewDetails(alert)}>
              <VisibilityIcon />
            </IconButton>
          </Box>
        </Box>

        <Typography variant="body2" color="text.secondary" paragraph>
          {alert.description}
        </Typography>

        <Box display="flex" flexWrap="wrap" gap={0.5} mb={2}>
          {alert.tags.map((tag) => (
            <Chip key={tag} label={tag} size="small" variant="outlined" />
          ))}
        </Box>

        <Box display="flex" justifyContent="space-between" alignItems="center" mb={2}>
          <Box display="flex" alignItems="center">
            {alert.assignedTo && (
              <Box display="flex" alignItems="center" mr={2}>
                <Avatar sx={{ width: 24, height: 24, mr: 1 }}>
                  {alert.assignedTo.avatar ? (
                    <img src={alert.assignedTo.avatar} alt={alert.assignedTo.name} />
                  ) : (
                    <PersonIcon fontSize="small" />
                  )}
                </Avatar>
                <Typography variant="caption">{alert.assignedTo.name}</Typography>
              </Box>
            )}
            <Typography variant="caption" color="text.secondary">
              {format(new Date(alert.createdAt), 'MM-dd HH:mm', { locale: zhCN })}
            </Typography>
          </Box>
          <Box display="flex" gap={0.5}>
            {alert.status === 'active' && (
              <Button size="small" onClick={() => handleAcknowledge(alert)}>
                确认
              </Button>
            )}
            {alert.status === 'acknowledged' && (
              <Button size="small" variant="outlined" onClick={() => handleResolve(alert)}>
                解决
              </Button>
            )}
            <Button size="small" variant="outlined" onClick={() => handleEscalate(alert)}>
              升级
            </Button>
          </Box>
        </Box>

        {alert.dueDate && (
          <Box display="flex" alignItems="center" color="text.secondary">
            <ScheduleIcon fontSize="small" sx={{ mr: 1 }} />
            <Typography variant="caption">
              截止时间: {format(new Date(alert.dueDate), 'MM-dd HH:mm', { locale: zhCN })}
            </Typography>
          </Box>
        )}
      </CardContent>
    </Card>
  );

  const tabs = [
    { label: '全部告警', value: 'all', count: filteredAlerts.length },
    { label: '活跃告警', value: 'active', count: filteredAlerts.filter(a => a.status === 'active').length },
    { label: '调查中', value: 'investigating', count: filteredAlerts.filter(a => a.status === 'investigating').length },
    { label: '已解决', value: 'resolved', count: filteredAlerts.filter(a => a.status === 'resolved').length },
  ];

  return (
    <Box>
      {/* 头部控制栏 */}
      <Card sx={{ mb: 3 }}>
        <CardContent>
          <Box display="flex" alignItems="center" justifyContent="space-between" mb={2}>
            <Box display="flex" alignItems="center">
              <WarningIcon sx={{ mr: 1, fontSize: 32 }} />
              <Typography variant="h4">风险告警</Typography>
              <Badge badgeContent={filteredAlerts.filter(a => a.status === 'active').length} color="error" sx={{ ml: 2 }}>
                <NotificationsIcon />
              </Badge>
            </Box>
            <Box display="flex" alignItems="center" gap={2}>
              <Button variant="outlined" startIcon={<FilterIcon />}>
                高级过滤
              </Button>
              <Button variant="outlined" startIcon={<SortIcon />}>
                排序
              </Button>
            </Box>
          </Box>

          <Grid container spacing={2} alignItems="center">
            <Grid item xs={12} md={4}>
              <TextField
                fullWidth
                placeholder="搜索告警..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                InputProps={{
                  startAdornment: <SearchIcon />,
                }}
              />
            </Grid>
            <Grid item xs={12} md={2}>
              <FormControl fullWidth>
                <InputLabel>严重程度</InputLabel>
                <Select
                  value={filterSeverity}
                  onChange={(e) => setFilterSeverity(e.target.value)}
                >
                  <MenuItem value="all">全部</MenuItem>
                  <MenuItem value="critical">严重</MenuItem>
                  <MenuItem value="high">高</MenuItem>
                  <MenuItem value="medium">中</MenuItem>
                  <MenuItem value="low">低</MenuItem>
                </Select>
              </FormControl>
            </Grid>
            <Grid item xs={12} md={2}>
              <FormControl fullWidth>
                <InputLabel>状态</InputLabel>
                <Select
                  value={filterStatus}
                  onChange={(e) => setFilterStatus(e.target.value)}
                >
                  <MenuItem value="all">全部</MenuItem>
                  <MenuItem value="active">活跃</MenuItem>
                  <MenuItem value="acknowledged">已确认</MenuItem>
                  <MenuItem value="investigating">调查中</MenuItem>
                  <MenuItem value="resolved">已解决</MenuItem>
                </Select>
              </FormControl>
            </Grid>
            <Grid item xs={12} md={2}>
              <FormControl fullWidth>
                <InputLabel>类型</InputLabel>
                <Select
                  value={filterType}
                  onChange={(e) => setFilterType(e.target.value)}
                >
                  <MenuItem value="all">全部</MenuItem>
                  <MenuItem value="security">安全风险</MenuItem>
                  <MenuItem value="compliance">合规风险</MenuItem>
                  <MenuItem value="performance">性能风险</MenuItem>
                  <MenuItem value="data">数据风险</MenuItem>
                </Select>
              </FormControl>
            </Grid>
            <Grid item xs={12} md={2}>
              <Button
                fullWidth
                variant="outlined"
                onClick={() => {
                  setSearchTerm('');
                  setFilterSeverity('all');
                  setFilterStatus('all');
                  setFilterType('all');
                }}
              >
                清除过滤
              </Button>
            </Grid>
          </Grid>
        </CardContent>
      </Card>

      {/* 标签页 */}
      <Card sx={{ mb: 3 }}>
        <Tabs value={selectedTab} onChange={(e, newValue) => setSelectedTab(newValue)}>
          {tabs.map((tab) => (
            <Tab
              key={tab.value}
              label={
                <Box display="flex" alignItems="center">
                  {tab.label}
                  <Badge badgeContent={tab.count} color="primary" sx={{ ml: 1 }} />
                </Box>
              }
            />
          ))}
        </Tabs>
      </Card>

      {/* 告警列表 */}
      {loading ? (
        <Box display="flex" justifyContent="center" py={4}>
          <CircularProgress />
        </Box>
      ) : filteredAlerts.length === 0 ? (
        <Card>
          <CardContent>
            <Box textAlign="center" py={4}>
              <WarningIcon sx={{ fontSize: 64, color: 'text.secondary', mb: 2 }} />
              <Typography variant="h6" color="text.secondary">
                没有找到告警
              </Typography>
              <Typography variant="body2" color="text.secondary">
                尝试调整搜索条件
              </Typography>
            </Box>
          </CardContent>
        </Card>
      ) : (
        <Box>
          {filteredAlerts.map((alert) => (
            <AlertCard key={alert.id} alert={alert} />
          ))}
        </Box>
      )}

      {/* 告警详情对话框 */}
      <Dialog
        open={detailDialog}
        onClose={() => setDetailDialog(false)}
        maxWidth="md"
        fullWidth
      >
        <DialogTitle>
          <Box display="flex" alignItems="center">
            {selectedAlert && getSeverityIcon(selectedAlert.severity)}
            <Typography sx={{ ml: 1 }}>{selectedAlert?.title}</Typography>
          </Box>
        </DialogTitle>
        <DialogContent>
          {selectedAlert && (
            <Box>
              <Typography variant="body1" paragraph>
                {selectedAlert.description}
              </Typography>
              
              <Divider sx={{ my: 2 }} />
              
              <Grid container spacing={2}>
                <Grid item xs={6}>
                  <Typography variant="subtitle2" color="text.secondary">
                    严重程度
                  </Typography>
                  <Chip
                    label={selectedAlert.severity}
                    color={getSeverityColor(selectedAlert.severity) as any}
                    size="small"
                  />
                </Grid>
                <Grid item xs={6}>
                  <Typography variant="subtitle2" color="text.secondary">
                    状态
                  </Typography>
                  <Chip
                    label={getStatusText(selectedAlert.status)}
                    color={getStatusColor(selectedAlert.status) as any}
                    size="small"
                  />
                </Grid>
                <Grid item xs={6}>
                  <Typography variant="subtitle2" color="text.secondary">
                    类型
                  </Typography>
                  <Typography>{getTypeText(selectedAlert.type)}</Typography>
                </Grid>
                <Grid item xs={6}>
                  <Typography variant="subtitle2" color="text.secondary">
                    来源
                  </Typography>
                  <Typography>{selectedAlert.source}</Typography>
                </Grid>
                <Grid item xs={6}>
                  <Typography variant="subtitle2" color="text.secondary">
                    创建时间
                  </Typography>
                  <Typography>
                    {format(new Date(selectedAlert.createdAt), 'yyyy-MM-dd HH:mm:ss', { locale: zhCN })}
                  </Typography>
                </Grid>
                <Grid item xs={6}>
                  <Typography variant="subtitle2" color="text.secondary">
                    更新时间
                  </Typography>
                  <Typography>
                    {format(new Date(selectedAlert.updatedAt), 'yyyy-MM-dd HH:mm:ss', { locale: zhCN })}
                  </Typography>
                </Grid>
              </Grid>

              {selectedAlert.assignedTo && (
                <Box mt={2}>
                  <Typography variant="subtitle2" color="text.secondary" gutterBottom>
                    负责人
                  </Typography>
                  <Box display="flex" alignItems="center">
                    <Avatar sx={{ width: 32, height: 32, mr: 1 }}>
                      {selectedAlert.assignedTo.avatar ? (
                        <img src={selectedAlert.assignedTo.avatar} alt={selectedAlert.assignedTo.name} />
                      ) : (
                        <PersonIcon />
                      )}
                    </Avatar>
                    <Typography>{selectedAlert.assignedTo.name}</Typography>
                  </Box>
                </Box>
              )}

              {selectedAlert.impact && (
                <Box mt={2}>
                  <Typography variant="subtitle2" color="text.secondary" gutterBottom>
                    影响评估
                  </Typography>
                  <Typography variant="body2" paragraph>
                    {selectedAlert.impact.description}
                  </Typography>
                  <Typography variant="body2" color="text.secondary">
                    影响级别: {selectedAlert.impact.level}
                  </Typography>
                  {selectedAlert.impact.estimatedCost && (
                    <Typography variant="body2" color="text.secondary">
                      预估成本: ¥{selectedAlert.impact.estimatedCost.toLocaleString()}
                    </Typography>
                  )}
                </Box>
              )}

              {selectedAlert.evidence && selectedAlert.evidence.length > 0 && (
                <Box mt={2}>
                  <Typography variant="subtitle2" color="text.secondary" gutterBottom>
                    证据材料
                  </Typography>
                  <List dense>
                    {selectedAlert.evidence.map((evidence, index) => (
                      <ListItem key={index}>
                        <ListItemIcon>
                          <AssignmentIcon />
                        </ListItemIcon>
                        <ListItemText
                          primary={evidence.name}
                          secondary={`${evidence.type} | ${evidence.size ? `${evidence.size} bytes` : ''}`}
                        />
                      </ListItem>
                    ))}
                  </List>
                </Box>
              )}

              {selectedAlert.resolution && (
                <Box mt={2}>
                  <Typography variant="subtitle2" color="text.secondary" gutterBottom>
                    解决方案
                  </Typography>
                  <Typography variant="body2" paragraph>
                    {selectedAlert.resolution.description}
                  </Typography>
                  <Typography variant="body2" color="text.secondary">
                    解决人: {selectedAlert.resolution.resolvedBy}
                  </Typography>
                  <Typography variant="body2" color="text.secondary">
                    解决时间: {format(new Date(selectedAlert.resolution.resolvedAt), 'yyyy-MM-dd HH:mm:ss', { locale: zhCN })}
                  </Typography>
                </Box>
              )}
            </Box>
          )}
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setDetailDialog(false)}>
            关闭
          </Button>
          {selectedAlert && selectedAlert.status === 'active' && (
            <Button variant="contained" onClick={() => handleAcknowledge(selectedAlert)}>
              确认告警
            </Button>
          )}
          {selectedAlert && selectedAlert.status === 'acknowledged' && (
            <Button variant="contained" onClick={() => handleResolve(selectedAlert)}>
              标记解决
            </Button>
          )}
        </DialogActions>
      </Dialog>
    </Box>
  );
};

export default RiskAlerts;
