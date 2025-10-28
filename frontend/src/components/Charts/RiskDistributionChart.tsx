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
  Checkbox
} from '@mui/material';
import {
  Error as ErrorIcon,
  Warning as WarningIcon,
  Info as InfoIcon,
  Check as CheckIcon,
  TrendingUp as TrendingUpIcon,
  TrendingDown as TrendingDownIcon,
  TrendingFlat as TrendingFlatIcon,
  PieChart as PieChartIcon,
  GetApp as GetAppIcon,
  Settings as SettingsIcon,
  Refresh
} from '@mui/icons-material';
import {
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip as RechartsTooltip,
  Legend
} from 'recharts';

interface RiskData {
  id: string;
  category: string;
  severity: 'low' | 'medium' | 'high' | 'critical';
  count: number;
  percentage: number;
  trend: 'up' | 'down' | 'stable';
  change: number;
  description: string;
  color: string;
  lastUpdated: string;
}

interface RiskDistributionChartProps {
  data?: RiskData[];
  onDataUpdate?: (data: RiskData[]) => void;
  onExport?: () => void;
  onSettings?: () => void;
}

const RiskDistributionChart: React.FC<RiskDistributionChartProps> = ({
  data = [],
  onDataUpdate,
  onExport,
  onSettings,
}) => {
  const [chartData, setChartData] = useState<RiskData[]>(data);
  const [loading, setLoading] = useState(false);
  const [selectedChart, setSelectedChart] = useState<'pie' | 'bar' | 'treemap'>('pie');
  const [timeRange, setTimeRange] = useState('30d');
  const [filterSeverity, setFilterSeverity] = useState<string>('all');
  const [sortBy, setSortBy] = useState<string>('count');
  const [sortOrder, setSortOrder] = useState<'asc' | 'desc'>('desc');
  const [showTrends, setShowTrends] = useState(true);
  const [showPercentages, setShowPercentages] = useState(true);
  const [selectedData, setSelectedData] = useState<RiskData | null>(null);
  const [detailDialog, setDetailDialog] = useState(false);

  // 模拟数据
  const mockData: RiskData[] = [
    {
      id: '1',
      category: '数据安全',
      severity: 'critical',
      count: 15,
      percentage: 35.7,
      trend: 'up',
      change: 12.5,
      description: '数据泄露、未授权访问等安全风险',
      color: '#f44336',
      lastUpdated: '2024-01-22T14:30:00Z',
    },
    {
      id: '2',
      category: '合规性',
      severity: 'high',
      count: 12,
      percentage: 28.6,
      trend: 'down',
      change: -8.3,
      description: 'GDPR、SOX等合规性风险',
      color: '#ff9800',
      lastUpdated: '2024-01-22T14:30:00Z',
    },
    {
      id: '3',
      category: '系统性能',
      severity: 'medium',
      count: 8,
      percentage: 19.0,
      trend: 'stable',
      change: 0,
      description: '系统响应时间、可用性等性能风险',
      color: '#2196f3',
      lastUpdated: '2024-01-22T14:30:00Z',
    },
    {
      id: '4',
      category: '操作风险',
      severity: 'medium',
      count: 5,
      percentage: 11.9,
      trend: 'up',
      change: 25.0,
      description: '人为错误、流程缺陷等操作风险',
      color: '#9c27b0',
      lastUpdated: '2024-01-22T14:30:00Z',
    },
    {
      id: '5',
      category: '技术风险',
      severity: 'low',
      count: 2,
      percentage: 4.8,
      trend: 'down',
      change: -33.3,
      description: '技术债务、架构风险等技术风险',
      color: '#4caf50',
      lastUpdated: '2024-01-22T14:30:00Z',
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
    filterSeverity === 'all' || item.severity === filterSeverity
  );

  const sortedData = [...filteredData].sort((a, b) => {
    let aValue: any = a[sortBy as keyof RiskData];
    let bValue: any = b[sortBy as keyof RiskData];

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

  const PieChart: React.FC = () => (
    <Box>
      <Typography variant="h6" gutterBottom>
        风险分布饼图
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
                <Typography variant="subtitle1">{item.category}</Typography>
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

  const BarChart: React.FC = () => (
    <Box>
      <Typography variant="h6" gutterBottom>
        风险分布柱状图
      </Typography>
      <Box>
        {sortedData.map((item) => (
          <Box key={item.id} mb={2}>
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
                <Typography variant="body1">{item.category}</Typography>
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
            {showTrends && (
              <Box display="flex" alignItems="center" mt={1}>
                {getTrendIcon(item.trend)}
                <Typography variant="caption" color="text.secondary" sx={{ ml: 1 }}>
                  {item.trend === 'up' ? '上升' : item.trend === 'down' ? '下降' : '稳定'} {item.change > 0 ? '+' : ''}{item.change.toFixed(1)}%
                </Typography>
              </Box>
            )}
          </Box>
        ))}
      </Box>
    </Box>
  );

  const TreemapChart: React.FC = () => (
    <Box>
      <Typography variant="h6" gutterBottom>
        风险分布树状图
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
                    {item.category}
                  </Typography>
                  {getSeverityIcon(item.severity)}
                </Box>
                <Typography variant="h4">
                  {item.count}
                </Typography>
                <Typography variant="body2" sx={{ opacity: 0.8 }}>
                  {item.percentage.toFixed(1)}%
                </Typography>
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
          风险统计摘要
        </Typography>
        <Grid container spacing={2}>
          <Grid item xs={6} sm={3}>
            <Box textAlign="center">
              <Typography variant="h4" color="primary">
                {totalCount}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                总风险数
              </Typography>
            </Box>
          </Grid>
          <Grid item xs={6} sm={3}>
            <Box textAlign="center">
              <Typography variant="h4" color="error.main">
                {chartData.filter(item => item.severity === 'critical').length}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                严重风险
              </Typography>
            </Box>
          </Grid>
          <Grid item xs={6} sm={3}>
            <Box textAlign="center">
              <Typography variant="h4" color="warning.main">
                {chartData.filter(item => item.severity === 'high').length}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                高风险
              </Typography>
            </Box>
          </Grid>
          <Grid item xs={6} sm={3}>
            <Box textAlign="center">
              <Typography variant="h4" color="info.main">
                {chartData.filter(item => item.severity === 'medium').length}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                中风险
              </Typography>
            </Box>
          </Grid>
        </Grid>
      </CardContent>
    </Card>
  );

  const renderChart = () => {
    switch (selectedChart) {
      case 'pie':
        return <PieChart />;
      case 'bar':
        return <BarChart />;
      case 'treemap':
        return <TreemapChart />;
      default:
        return <PieChart />;
    }
  };

  return (
    <Box>
      {/* 头部控制栏 */}
      <Card sx={{ mb: 3 }}>
        <CardContent>
          <Box display="flex" alignItems="center" justifyContent="space-between" mb={2}>
            <Box display="flex" alignItems="center">
              <PieChartIcon sx={{ mr: 1, fontSize: 32 }} />
              <Typography variant="h4">风险分布图表</Typography>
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
                  <MenuItem value="pie">饼图</MenuItem>
                  <MenuItem value="bar">柱状图</MenuItem>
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
                <InputLabel>排序方式</InputLabel>
                <Select
                  value={sortBy}
                  onChange={(e) => setSortBy(e.target.value)}
                >
                  <MenuItem value="count">数量</MenuItem>
                  <MenuItem value="percentage">百分比</MenuItem>
                  <MenuItem value="category">类别</MenuItem>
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
            <Grid item xs={12} md={3}>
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
            </Grid>
          </Grid>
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
            <Typography sx={{ ml: 1 }}>{selectedData?.category}</Typography>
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
                    风险数量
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

export default RiskDistributionChart;
