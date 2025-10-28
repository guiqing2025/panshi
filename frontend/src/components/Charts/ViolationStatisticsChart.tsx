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
  FormGroup,
  FormControlLabel,
  Checkbox,
  TableContainer,
  Table,
  TableHead,
  TableRow,
  TableCell,
  TableBody
} from '@mui/material';
import {
  Error as ErrorIcon,
  Warning as WarningIcon,
  Info as InfoIcon,
  Check as CheckIcon,
  TrendingUp as TrendingUpIcon,
  TrendingDown as TrendingDownIcon,
  TrendingFlat as TrendingFlatIcon,
  BarChart as BarChartIcon,
  PieChart as PieChartIcon,
  GetApp as GetAppIcon,
  Settings as SettingsIcon,
  Refresh
} from '@mui/icons-material';
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip as RechartsTooltip,
  Legend,
  PieChart,
  Pie,
  Cell,
  LineChart,
  Line,
  AreaChart,
  Area
} from 'recharts';

interface ViolationData {
  id: string;
  category: string;
  type: string;
  severity: 'low' | 'medium' | 'high' | 'critical';
  count: number;
  percentage: number;
  trend: 'up' | 'down' | 'stable';
  change: number;
  description: string;
  color: string;
  lastUpdated: string;
  resolved: number;
  pending: number;
  total: number;
}

interface ViolationStatisticsChartProps {
  data?: ViolationData[];
  onDataUpdate?: (data: ViolationData[]) => void;
  onExport?: () => void;
  onSettings?: () => void;
}

const ViolationStatisticsChart: React.FC<ViolationStatisticsChartProps> = ({
  data = [],
  onDataUpdate,
  onExport,
  onSettings,
}) => {
  const [chartData, setChartData] = useState<ViolationData[]>(data);
  const [loading, setLoading] = useState(false);
  const [selectedChart, setSelectedChart] = useState<'bar' | 'pie' | 'treemap'>('bar');
  const [timeRange, setTimeRange] = useState('30d');
  const [filterSeverity, setFilterSeverity] = useState<string>('all');
  const [filterCategory, setFilterCategory] = useState<string>('all');
  const [sortBy, setSortBy] = useState<string>('count');
  const [sortOrder, setSortOrder] = useState<'asc' | 'desc'>('desc');
  const [showTrends, setShowTrends] = useState(true);
  const [showPercentages, setShowPercentages] = useState(true);
  const [selectedData, setSelectedData] = useState<ViolationData | null>(null);
  const [detailDialog, setDetailDialog] = useState(false);

  // 模拟数据
  const mockData: ViolationData[] = [
    {
      id: '1',
      category: '数据保护',
      type: 'GDPR违规',
      severity: 'critical',
      count: 8,
      percentage: 32.0,
      trend: 'up',
      change: 14.3,
      description: '个人数据保护相关违规',
      color: '#f44336',
      lastUpdated: '2024-01-22T14:30:00Z',
      resolved: 3,
      pending: 5,
      total: 8,
    },
    {
      id: '2',
      category: '访问控制',
      type: '未授权访问',
      severity: 'high',
      count: 6,
      percentage: 24.0,
      trend: 'down',
      change: -25.0,
      description: '未授权访问系统资源',
      color: '#ff9800',
      lastUpdated: '2024-01-22T14:30:00Z',
      resolved: 4,
      pending: 2,
      total: 6,
    },
    {
      id: '3',
      category: '数据完整性',
      type: '数据篡改',
      severity: 'high',
      count: 4,
      percentage: 16.0,
      trend: 'stable',
      change: 0,
      description: '数据被未授权修改',
      color: '#ff5722',
      lastUpdated: '2024-01-22T14:30:00Z',
      resolved: 2,
      pending: 2,
      total: 4,
    },
    {
      id: '4',
      category: '系统安全',
      type: '安全漏洞',
      severity: 'medium',
      count: 3,
      percentage: 12.0,
      trend: 'up',
      change: 50.0,
      description: '系统安全漏洞利用',
      color: '#2196f3',
      lastUpdated: '2024-01-22T14:30:00Z',
      resolved: 1,
      pending: 2,
      total: 3,
    },
    {
      id: '5',
      category: '操作规范',
      type: '流程违规',
      severity: 'medium',
      count: 2,
      percentage: 8.0,
      trend: 'down',
      change: -33.3,
      description: '操作流程不符合规范',
      color: '#9c27b0',
      lastUpdated: '2024-01-22T14:30:00Z',
      resolved: 2,
      pending: 0,
      total: 2,
    },
    {
      id: '6',
      category: '审计跟踪',
      type: '日志缺失',
      severity: 'low',
      count: 2,
      percentage: 8.0,
      trend: 'stable',
      change: 0,
      description: '审计日志记录不完整',
      color: '#4caf50',
      lastUpdated: '2024-01-22T14:30:00Z',
      resolved: 1,
      pending: 1,
      total: 2,
    },
  ];

  useEffect(() => {
    setChartData(mockData);
  }, []);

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

  const getSeverityText = (severity: string) => {
    switch (severity) {
      case 'critical':
        return '严重';
      case 'high':
        return '高';
      case 'medium':
        return '中';
      case 'low':
        return '低';
      default:
        return severity;
    }
  };

  const filteredData = chartData.filter(item => 
    (filterSeverity === 'all' || item.severity === filterSeverity) &&
    (filterCategory === 'all' || item.category === filterCategory)
  );

  const sortedData = [...filteredData].sort((a, b) => {
    let aValue: any = a[sortBy as keyof ViolationData];
    let bValue: any = b[sortBy as keyof ViolationData];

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

  const totalCount = chartData.reduce((sum, item) => sum + item.count, 0);
  const totalResolved = chartData.reduce((sum, item) => sum + item.resolved, 0);
  const totalPending = chartData.reduce((sum, item) => sum + item.pending, 0);

  const BarChart: React.FC = () => (
    <Box>
      <Typography variant="h6" gutterBottom>
        违规统计柱状图
      </Typography>
      <Box>
        {sortedData.map((item) => (
          <Box key={item.id} mb={3}>
            <Box display="flex" justifyContent="space-between" alignItems="center" mb={1}>
              <Box display="flex" alignItems="center">
                <Box
                  sx={{
                    width: 16,
                    height: 16,
                    borderRadius: '50%',
                    backgroundColor: item.color,
                    mr: 1,
                  }}
                />
                <Typography variant="body1">{item.type}</Typography>
                <Chip
                  label={getSeverityText(item.severity)}
                  color={getSeverityColor(item.severity) as any}
                  size="small"
                  sx={{ ml: 1 }}
                />
              </Box>
              <Box display="flex" alignItems="center">
                <Typography variant="h6" sx={{ mr: 1 }}>
                  {item.count}
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  ({item.percentage.toFixed(1)}%)
                </Typography>
              </Box>
            </Box>
            <LinearProgress
              variant="determinate"
              value={item.percentage}
              sx={{
                height: 8,
                borderRadius: 4,
                backgroundColor: 'rgba(0, 0, 0, 0.1)',
                '& .MuiLinearProgress-bar': {
                  backgroundColor: item.color,
                },
              }}
            />
            <Box display="flex" justifyContent="space-between" alignItems="center" mt={1}>
              <Box display="flex" alignItems="center">
                <Typography variant="caption" color="text.secondary">
                  已解决: {item.resolved} | 待处理: {item.pending}
                </Typography>
              </Box>
              {showTrends && (
                <Box display="flex" alignItems="center">
                  {getTrendIcon(item.trend)}
                  <Typography variant="caption" color="text.secondary" sx={{ ml: 1 }}>
                    {item.trend === 'up' ? '上升' : item.trend === 'down' ? '下降' : '稳定'} {item.change > 0 ? '+' : ''}{item.change.toFixed(1)}%
                  </Typography>
                </Box>
              )}
            </Box>
          </Box>
        ))}
      </Box>
    </Box>
  );

  const PieChart: React.FC = () => (
    <Box>
      <Typography variant="h6" gutterBottom>
        违规统计饼图
      </Typography>
      <Box display="flex" flexWrap="wrap" gap={2} mb={3}>
        {sortedData.map((item) => (
          <Card
            key={item.id}
            sx={{
              minWidth: 200,
              cursor: 'pointer',
              border: selectedData?.id === item.id ? '2px solid #1976d2' : '1px solid #e0e0e0',
            }}
            onClick={() => {
              setSelectedData(item);
              setDetailDialog(true);
            }}
          >
            <CardContent>
              <Box display="flex" alignItems="center" mb={1}>
                <Box
                  sx={{
                    width: 16,
                    height: 16,
                    borderRadius: '50%',
                    backgroundColor: item.color,
                    mr: 1,
                  }}
                />
                <Typography variant="subtitle1">{item.type}</Typography>
              </Box>
              <Typography variant="h4" color="primary">
                {item.count}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                {item.percentage.toFixed(1)}%
              </Typography>
              <Box display="flex" alignItems="center" mt={1}>
                {getSeverityIcon(item.severity)}
                <Typography variant="caption" sx={{ ml: 1 }}>
                  {getSeverityText(item.severity)}
                </Typography>
              </Box>
              <Box display="flex" justifyContent="space-between" mt={1}>
                <Typography variant="caption" color="text.secondary">
                  已解决: {item.resolved}
                </Typography>
                <Typography variant="caption" color="text.secondary">
                  待处理: {item.pending}
                </Typography>
              </Box>
              {showTrends && (
                <Box display="flex" alignItems="center" mt={1}>
                  {getTrendIcon(item.trend)}
                  <Typography variant="caption" color="text.secondary" sx={{ ml: 1 }}>
                    {item.change > 0 ? '+' : ''}{item.change.toFixed(1)}%
                  </Typography>
                </Box>
              )}
            </CardContent>
          </Card>
        ))}
      </Box>
    </Box>
  );

  const TreemapChart: React.FC = () => (
    <Box>
      <Typography variant="h6" gutterBottom>
        违规统计树状图
      </Typography>
      <Grid container spacing={2}>
        {sortedData.map((item) => (
          <Grid item xs={12} sm={6} md={4} key={item.id}>
            <Card
              sx={{
                height: 120,
                cursor: 'pointer',
                border: selectedData?.id === item.id ? '2px solid #1976d2' : '1px solid #e0e0e0',
                backgroundColor: item.color,
                color: 'white',
                '&:hover': {
                  transform: 'scale(1.02)',
                  transition: 'transform 0.2s',
                },
              }}
              onClick={() => {
                setSelectedData(item);
                setDetailDialog(true);
              }}
            >
              <CardContent>
                <Box display="flex" justifyContent="space-between" alignItems="flex-start" mb={1}>
                  <Typography variant="subtitle1" noWrap>
                    {item.type}
                  </Typography>
                  {getSeverityIcon(item.severity)}
                </Box>
                <Typography variant="h4">
                  {item.count}
                </Typography>
                <Typography variant="body2" sx={{ opacity: 0.8 }}>
                  {item.percentage.toFixed(1)}%
                </Typography>
                <Box display="flex" justifyContent="space-between" mt={1}>
                  <Typography variant="caption" sx={{ opacity: 0.8 }}>
                    已解决: {item.resolved}
                  </Typography>
                  <Typography variant="caption" sx={{ opacity: 0.8 }}>
                    待处理: {item.pending}
                  </Typography>
                </Box>
                {showTrends && (
                  <Box display="flex" alignItems="center" mt={1}>
                    {getTrendIcon(item.trend)}
                    <Typography variant="caption" sx={{ ml: 1, opacity: 0.8 }}>
                      {item.change > 0 ? '+' : ''}{item.change.toFixed(1)}%
                    </Typography>
                  </Box>
                )}
              </CardContent>
            </Card>
          </Grid>
        ))}
      </Grid>
    </Box>
  );

  const SummaryStats: React.FC = () => (
    <Card>
      <CardContent>
        <Typography variant="h6" gutterBottom>
          违规统计摘要
        </Typography>
        <Grid container spacing={2}>
          <Grid item xs={6} sm={3}>
            <Box textAlign="center">
              <Typography variant="h4" color="primary">
                {totalCount}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                总违规数
              </Typography>
            </Box>
          </Grid>
          <Grid item xs={6} sm={3}>
            <Box textAlign="center">
              <Typography variant="h4" color="success.main">
                {totalResolved}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                已解决
              </Typography>
            </Box>
          </Grid>
          <Grid item xs={6} sm={3}>
            <Box textAlign="center">
              <Typography variant="h4" color="warning.main">
                {totalPending}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                待处理
              </Typography>
            </Box>
          </Grid>
          <Grid item xs={6} sm={3}>
            <Box textAlign="center">
              <Typography variant="h4" color="info.main">
                {((totalResolved / totalCount) * 100).toFixed(1)}%
              </Typography>
              <Typography variant="body2" color="text.secondary">
                解决率
              </Typography>
            </Box>
          </Grid>
        </Grid>
      </CardContent>
    </Card>
  );

  const renderChart = () => {
    switch (selectedChart) {
      case 'bar':
        return <BarChart />;
      case 'pie':
        return <PieChart />;
      case 'treemap':
        return <TreemapChart />;
      default:
        return <BarChart />;
    }
  };

  return (
    <Box>
      {/* 头部控制栏 */}
      <Card sx={{ mb: 3 }}>
        <CardContent>
          <Box display="flex" alignItems="center" justifyContent="space-between" mb={2}>
            <Box display="flex" alignItems="center">
              <BarChartIcon sx={{ mr: 1, fontSize: 32 }} />
              <Typography variant="h4">违规统计图表</Typography>
            </Box>
            <Box display="flex" alignItems="center" gap={2}>
              <FormControl size="small" sx={{ minWidth: 120 }}>
                <InputLabel>时间范围</InputLabel>
                <Select
                  value={timeRange}
                  onChange={(e) => setTimeRange(e.target.value)}
                >
                  <MenuItem value="7d">最近7天</MenuItem>
                  <MenuItem value="30d">最近30天</MenuItem>
                  <MenuItem value="90d">最近90天</MenuItem>
                  <MenuItem value="1y">最近1年</MenuItem>
                </Select>
              </FormControl>
              <FormControl size="small" sx={{ minWidth: 120 }}>
                <InputLabel>图表类型</InputLabel>
                <Select
                  value={selectedChart}
                  onChange={(e) => setSelectedChart(e.target.value as any)}
                >
                  <MenuItem value="bar">柱状图</MenuItem>
                  <MenuItem value="pie">饼图</MenuItem>
                  <MenuItem value="treemap">树状图</MenuItem>
                </Select>
              </FormControl>
              <IconButton onClick={onExport}>
                <GetAppIcon />
              </IconButton>
              <IconButton onClick={onSettings}>
                <SettingsIcon />
              </IconButton>
            </Box>
          </Box>

          <Grid container spacing={2} alignItems="center">
            <Grid item xs={12} md={3}>
              <FormControl fullWidth size="small">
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
            <Grid item xs={12} md={3}>
              <FormControl fullWidth size="small">
                <InputLabel>类别</InputLabel>
                <Select
                  value={filterCategory}
                  onChange={(e) => setFilterCategory(e.target.value)}
                >
                  <MenuItem value="all">全部</MenuItem>
                  <MenuItem value="数据保护">数据保护</MenuItem>
                  <MenuItem value="访问控制">访问控制</MenuItem>
                  <MenuItem value="数据完整性">数据完整性</MenuItem>
                  <MenuItem value="系统安全">系统安全</MenuItem>
                  <MenuItem value="操作规范">操作规范</MenuItem>
                  <MenuItem value="审计跟踪">审计跟踪</MenuItem>
                </Select>
              </FormControl>
            </Grid>
            <Grid item xs={12} md={3}>
              <FormControl fullWidth size="small">
                <InputLabel>排序方式</InputLabel>
                <Select
                  value={sortBy}
                  onChange={(e) => setSortBy(e.target.value)}
                >
                  <MenuItem value="count">数量</MenuItem>
                  <MenuItem value="percentage">百分比</MenuItem>
                  <MenuItem value="type">类型</MenuItem>
                  <MenuItem value="severity">严重程度</MenuItem>
                </Select>
              </FormControl>
            </Grid>
            <Grid item xs={12} md={3}>
              <Button
                fullWidth
                variant="outlined"
                onClick={() => setSortOrder(sortOrder === 'asc' ? 'desc' : 'asc')}
              >
                {sortOrder === 'asc' ? '升序' : '降序'}
              </Button>
            </Grid>
          </Grid>

          <Box mt={2}>
            <FormGroup row>
              <FormControlLabel
                control={
                  <Checkbox
                    checked={showTrends}
                    onChange={(e) => setShowTrends(e.target.checked)}
                  />
                }
                label="显示趋势"
              />
              <FormControlLabel
                control={
                  <Checkbox
                    checked={showPercentages}
                    onChange={(e) => setShowPercentages(e.target.checked)}
                  />
                }
                label="显示百分比"
              />
            </FormGroup>
          </Box>
        </CardContent>
      </Card>

      {/* 统计摘要 */}
      <SummaryStats />

      {/* 图表内容 */}
      <Card sx={{ mt: 3 }}>
        <CardContent>
          {loading ? (
            <Box display="flex" justifyContent="center" py={4}>
              <CircularProgress />
            </Box>
          ) : (
            renderChart()
          )}
        </CardContent>
      </Card>

      {/* 详情对话框 */}
      <Dialog
        open={detailDialog}
        onClose={() => setDetailDialog(false)}
        maxWidth="sm"
        fullWidth
      >
        <DialogTitle>
          <Box display="flex" alignItems="center">
            {selectedData && getSeverityIcon(selectedData.severity)}
            <Typography sx={{ ml: 1 }}>{selectedData?.type}</Typography>
          </Box>
        </DialogTitle>
        <DialogContent>
          {selectedData && (
            <Box>
              <Typography variant="body1" paragraph>
                {selectedData.description}
              </Typography>
              
              <Divider sx={{ my: 2 }} />
              
              <Grid container spacing={2}>
                <Grid item xs={6}>
                  <Typography variant="subtitle2" color="text.secondary">
                    违规数量
                  </Typography>
                  <Typography variant="h6">{selectedData.count}</Typography>
                </Grid>
                <Grid item xs={6}>
                  <Typography variant="subtitle2" color="text.secondary">
                    占比
                  </Typography>
                  <Typography variant="h6">{selectedData.percentage.toFixed(1)}%</Typography>
                </Grid>
                <Grid item xs={6}>
                  <Typography variant="subtitle2" color="text.secondary">
                    严重程度
                  </Typography>
                  <Chip
                    label={getSeverityText(selectedData.severity)}
                    color={getSeverityColor(selectedData.severity) as any}
                    size="small"
                  />
                </Grid>
                <Grid item xs={6}>
                  <Typography variant="subtitle2" color="text.secondary">
                    趋势
                  </Typography>
                  <Box display="flex" alignItems="center">
                    {getTrendIcon(selectedData.trend)}
                    <Typography variant="body2" sx={{ ml: 1 }}>
                      {selectedData.trend === 'up' ? '上升' : selectedData.trend === 'down' ? '下降' : '稳定'} {selectedData.change > 0 ? '+' : ''}{selectedData.change.toFixed(1)}%
                    </Typography>
                  </Box>
                </Grid>
                <Grid item xs={6}>
                  <Typography variant="subtitle2" color="text.secondary">
                    已解决
                  </Typography>
                  <Typography variant="h6" color="success.main">{selectedData.resolved}</Typography>
                </Grid>
                <Grid item xs={6}>
                  <Typography variant="subtitle2" color="text.secondary">
                    待处理
                  </Typography>
                  <Typography variant="h6" color="warning.main">{selectedData.pending}</Typography>
                </Grid>
              </Grid>

              <Box mt={2}>
                <Typography variant="subtitle2" color="text.secondary" gutterBottom>
                  最后更新
                </Typography>
                <Typography variant="body2">
                  {format(new Date(selectedData.lastUpdated), 'yyyy-MM-dd HH:mm:ss', { locale: zhCN })}
                </Typography>
              </Box>
            </Box>
          )}
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setDetailDialog(false)}>
            关闭
          </Button>
          <Button variant="contained" onClick={() => setDetailDialog(false)}>
            查看详情
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
};

export default ViolationStatisticsChart;
