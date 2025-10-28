import React, { useState, useEffect } from 'react';
import { format } from 'date-fns';
import { zhCN } from 'date-fns/locale';
import {
  Check as CheckIcon,
  Warning as WarningIcon,
  Error as ErrorIcon,
  Info as InfoIcon,
  TrendingUp as TrendingUpIcon,
  TrendingDown as TrendingDownIcon,
  TrendingFlat as TrendingFlatIcon,
  Timeline as TimelineIcon,
  BarChart as BarChartIcon,
  PieChart as PieChartIcon,
  GetApp as GetAppIcon,
  Settings as SettingsIcon,
} from '@mui/icons-material';
import { 
  Box,
  Typography,
  LinearProgress,
  Card,
  CardContent,
  Grid,
  Chip,
  Tooltip,
  IconButton,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  FormGroup,
  FormControlLabel,
  Checkbox,
  CircularProgress,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Button,
  Divider,
  List,
  ListItem,
  ListItemIcon,
  ListItemText
} from '@mui/material';

interface TrendDataPoint {
  date: string;
  value: number;
  target?: number;
  change?: number;
  status: 'good' | 'warning' | 'critical';
  description?: string;
}

interface ComplianceTrendData {
  id: string;
  name: string;
  description: string;
  data: TrendDataPoint[];
  color: string;
  type: 'line' | 'bar' | 'area';
  unit: string;
  target?: number;
  threshold?: {
    warning: number;
    critical: number;
  };
  trend: 'up' | 'down' | 'stable';
  overallChange: number;
  lastUpdated: string;
}

interface ComplianceTrendChartProps {
  data?: ComplianceTrendData[];
  onDataUpdate?: (data: ComplianceTrendData[]) => void;
  onExport?: () => void;
  onSettings?: () => void;
}

const ComplianceTrendChart: React.FC<ComplianceTrendChartProps> = ({
  data = [],
  onDataUpdate,
  onExport,
  onSettings,
}) => {
  const [chartData, setChartData] = useState<ComplianceTrendData[]>(data);
  const [loading, setLoading] = useState(false);
  const [selectedChart, setSelectedChart] = useState<'line' | 'bar' | 'area'>('line');
  const [timeRange, setTimeRange] = useState('30d');
  const [selectedMetrics, setSelectedMetrics] = useState<string[]>([]);
  const [showTargets, setShowTargets] = useState(true);
  const [showTrends, setShowTrends] = useState(true);
  const [showForecast, setShowForecast] = useState(false);
  const [selectedData, setSelectedData] = useState<ComplianceTrendData | null>(null);
  const [detailDialog, setDetailDialog] = useState(false);

  // 模拟数据
  const mockData: ComplianceTrendData[] = [
    {
      id: '1',
      name: '合规性评分',
      description: '整体合规性评分趋势',
      data: [
        { date: '2024-01-01', value: 82.5, target: 85, change: 2.1, status: 'warning', description: 'Q1开始' },
        { date: '2024-01-08', value: 84.2, target: 85, change: 1.7, status: 'warning', description: '第一周' },
        { date: '2024-01-15', value: 86.8, target: 85, change: 2.6, status: 'good', description: '第二周' },
        { date: '2024-01-22', value: 87.5, target: 85, change: 0.7, status: 'good', description: '当前' },
      ],
      color: '#1976d2',
      type: 'line',
      unit: '%',
      target: 85,
      threshold: { warning: 80, critical: 70 },
      trend: 'up',
      overallChange: 5.0,
      lastUpdated: '2024-01-22T14:30:00Z',
    },
    {
      id: '2',
      name: '风险数量',
      description: '活跃风险数量变化趋势',
      data: [
        { date: '2024-01-01', value: 28, target: 20, change: -3.2, status: 'critical', description: 'Q1开始' },
        { date: '2024-01-08', value: 25, target: 20, change: -3.0, status: 'critical', description: '第一周' },
        { date: '2024-01-15', value: 22, target: 20, change: -3.0, status: 'warning', description: '第二周' },
        { date: '2024-01-22', value: 23, target: 20, change: 1.0, status: 'warning', description: '当前' },
      ],
      color: '#f44336',
      type: 'bar',
      unit: '个',
      target: 20,
      threshold: { warning: 25, critical: 30 },
      trend: 'down',
      overallChange: -17.9,
      lastUpdated: '2024-01-22T14:30:00Z',
    },
    {
      id: '3',
      name: '检查完成率',
      description: '合规检查完成率趋势',
      data: [
        { date: '2024-01-01', value: 89.2, target: 95, change: 1.8, status: 'warning', description: 'Q1开始' },
        { date: '2024-01-08', value: 91.5, target: 95, change: 2.3, status: 'warning', description: '第一周' },
        { date: '2024-01-15', value: 93.8, target: 95, change: 2.3, status: 'warning', description: '第二周' },
        { date: '2024-01-22', value: 94.2, target: 95, change: 0.4, status: 'warning', description: '当前' },
      ],
      color: '#4caf50',
      type: 'area',
      unit: '%',
      target: 95,
      threshold: { warning: 90, critical: 85 },
      trend: 'up',
      overallChange: 5.0,
      lastUpdated: '2024-01-22T14:30:00Z',
    },
    {
      id: '4',
      name: '用户满意度',
      description: '用户满意度评分趋势',
      data: [
        { date: '2024-01-01', value: 4.2, target: 4.5, change: 0.1, status: 'warning', description: 'Q1开始' },
        { date: '2024-01-08', value: 4.3, target: 4.5, change: 0.1, status: 'warning', description: '第一周' },
        { date: '2024-01-15', value: 4.4, target: 4.5, change: 0.1, status: 'warning', description: '第二周' },
        { date: '2024-01-22', value: 4.6, target: 4.5, change: 0.2, status: 'good', description: '当前' },
      ],
      color: '#ff9800',
      type: 'line',
      unit: '/5',
      target: 4.5,
      threshold: { warning: 4.0, critical: 3.5 },
      trend: 'up',
      overallChange: 9.5,
      lastUpdated: '2024-01-22T14:30:00Z',
    },
  ];

  useEffect(() => {
    setChartData(mockData);
    setSelectedMetrics(mockData.map(item => item.id));
  }, []);

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'good':
        return 'success';
      case 'warning':
        return 'warning';
      case 'critical':
        return 'error';
      default:
        return 'default';
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'good':
        return <CheckIcon color="success" />;
      case 'warning':
        return <WarningIcon color="warning" />;
      case 'critical':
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

  const getChartIcon = (type: string) => {
    switch (type) {
      case 'line':
        return <TimelineIcon />;
      case 'bar':
        return <BarChartIcon />;
      case 'area':
        return <PieChartIcon />;
      default:
        return <TimelineIcon />;
    }
  };

  const filteredData = chartData.filter(item => 
    selectedMetrics.includes(item.id)
  );

  const LineChart: React.FC<{ data: ComplianceTrendData }> = ({ data }) => (
    <Box>
      <Box display="flex" alignItems="center" mb={2}>
        <Box
          sx={{
            width: 16,
            height: 16,
            borderRadius: '50%',
            backgroundColor: data.color,
            mr: 1,
          }}
        />
        <Typography variant="h6">{data.name}</Typography>
        <Box ml="auto" display="flex" alignItems="center">
          {getTrendIcon(data.trend)}
          <Typography variant="body2" color="text.secondary" sx={{ ml: 1 }}>
            {data.trend === 'up' ? '上升' : data.trend === 'down' ? '下降' : '稳定'} {data.overallChange > 0 ? '+' : ''}{data.overallChange.toFixed(1)}%
          </Typography>
        </Box>
      </Box>
      
      <Box display="flex" alignItems="center" mb={2}>
        {data.data.map((point, index) => (
          <Box key={index} sx={{ flex: 1, textAlign: 'center' }}>
            <Typography variant="h6" color="primary">
              {point.value}{data.unit}
            </Typography>
            <Typography variant="caption" color="text.secondary">
              {format(new Date(point.date), 'MM-dd', { locale: zhCN })}
            </Typography>
            {point.change && (
              <Box display="flex" alignItems="center" justifyContent="center" mt={0.5}>
                {point.change > 0 ? <TrendingUpIcon fontSize="small" color="success" /> : <TrendingDownIcon fontSize="small" color="error" />}
                <Typography variant="caption" color="text.secondary" sx={{ ml: 0.5 }}>
                  {point.change > 0 ? '+' : ''}{point.change.toFixed(1)}%
                </Typography>
              </Box>
            )}
            {showTargets && data.target && (
              <Typography variant="caption" color="text.secondary">
                目标: {data.target}{data.unit}
              </Typography>
            )}
          </Box>
        ))}
      </Box>
      
      <LinearProgress
        variant="determinate"
        value={(data.data[data.data.length - 1]?.value || 0) / (data.target || 100) * 100}
        sx={{
          height: 8,
          borderRadius: 4,
          backgroundColor: 'rgba(0, 0, 0, 0.1)',
          '& .MuiLinearProgress-bar': {
            backgroundColor: data.color,
          },
        }}
      />
    </Box>
  );

  const BarChart: React.FC<{ data: ComplianceTrendData }> = ({ data }) => (
    <Box>
      <Box display="flex" alignItems="center" mb={2}>
        <Box
          sx={{
            width: 16,
            height: 16,
            borderRadius: '50%',
            backgroundColor: data.color,
            mr: 1,
          }}
        />
        <Typography variant="h6">{data.name}</Typography>
        <Box ml="auto" display="flex" alignItems="center">
          {getTrendIcon(data.trend)}
          <Typography variant="body2" color="text.secondary" sx={{ ml: 1 }}>
            {data.trend === 'up' ? '上升' : data.trend === 'down' ? '下降' : '稳定'} {data.overallChange > 0 ? '+' : ''}{data.overallChange.toFixed(1)}%
          </Typography>
        </Box>
      </Box>
      
      <Box display="flex" alignItems="end" height={200} mb={2}>
        {data.data.map((point, index) => (
          <Box key={index} sx={{ flex: 1, display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
            <Box
              sx={{
                width: '80%',
                height: `${(point.value / Math.max(...data.data.map(d => d.value))) * 150}px`,
                backgroundColor: data.color,
                borderRadius: '4px 4px 0 0',
                mb: 1,
                display: 'flex',
                alignItems: 'end',
                justifyContent: 'center',
              }}
            >
              <Typography variant="caption" color="white" sx={{ mb: 1 }}>
                {point.value}
              </Typography>
            </Box>
            <Typography variant="caption" color="text.secondary">
              {format(new Date(point.date), 'MM-dd', { locale: zhCN })}
            </Typography>
            {point.change && (
              <Box display="flex" alignItems="center" mt={0.5}>
                {point.change > 0 ? <TrendingUpIcon fontSize="small" color="success" /> : <TrendingDownIcon fontSize="small" color="error" />}
                <Typography variant="caption" color="text.secondary" sx={{ ml: 0.5 }}>
                  {point.change > 0 ? '+' : ''}{point.change.toFixed(1)}%
                </Typography>
              </Box>
            )}
          </Box>
        ))}
      </Box>
    </Box>
  );

  const AreaChart: React.FC<{ data: ComplianceTrendData }> = ({ data }) => (
    <Box>
      <Box display="flex" alignItems="center" mb={2}>
        <Box
          sx={{
            width: 16,
            height: 16,
            borderRadius: '50%',
            backgroundColor: data.color,
            mr: 1,
          }}
        />
        <Typography variant="h6">{data.name}</Typography>
        <Box ml="auto" display="flex" alignItems="center">
          {getTrendIcon(data.trend)}
          <Typography variant="body2" color="text.secondary" sx={{ ml: 1 }}>
            {data.trend === 'up' ? '上升' : data.trend === 'down' ? '下降' : '稳定'} {data.overallChange > 0 ? '+' : ''}{data.overallChange.toFixed(1)}%
          </Typography>
        </Box>
      </Box>
      
      <Box display="flex" alignItems="end" height={200} mb={2}>
        {data.data.map((point, index) => (
          <Box key={index} sx={{ flex: 1, display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
            <Box
              sx={{
                width: '100%',
                height: `${(point.value / Math.max(...data.data.map(d => d.value))) * 150}px`,
                backgroundColor: data.color,
                borderRadius: '4px',
                mb: 1,
                display: 'flex',
                alignItems: 'end',
                justifyContent: 'center',
                opacity: 0.7,
              }}
            >
              <Typography variant="caption" color="white" sx={{ mb: 1 }}>
                {point.value}
              </Typography>
            </Box>
            <Typography variant="caption" color="text.secondary">
              {format(new Date(point.date), 'MM-dd', { locale: zhCN })}
            </Typography>
            {point.change && (
              <Box display="flex" alignItems="center" mt={0.5}>
                {point.change > 0 ? <TrendingUpIcon fontSize="small" color="success" /> : <TrendingDownIcon fontSize="small" color="error" />}
                <Typography variant="caption" color="text.secondary" sx={{ ml: 0.5 }}>
                  {point.change > 0 ? '+' : ''}{point.change.toFixed(1)}%
                </Typography>
              </Box>
            )}
          </Box>
        ))}
      </Box>
    </Box>
  );

  const renderChart = (data: ComplianceTrendData) => {
    switch (selectedChart) {
      case 'line':
        return <LineChart data={data} />;
      case 'bar':
        return <BarChart data={data} />;
      case 'area':
        return <AreaChart data={data} />;
      default:
        return <LineChart data={data} />;
    }
  };

  const SummaryStats: React.FC = () => (
    <Card>
      <CardContent>
        <Typography variant="h6" gutterBottom>
          趋势统计摘要
        </Typography>
        <Grid container spacing={2}>
          {filteredData.map((item) => (
            <Grid item xs={12} sm={6} md={3} key={item.id}>
              <Box textAlign="center">
                <Typography variant="h4" color="primary">
                  {item.data[item.data.length - 1]?.value || 0}{item.unit}
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  {item.name}
                </Typography>
                <Box display="flex" alignItems="center" justifyContent="center" mt={1}>
                  {getTrendIcon(item.trend)}
                  <Typography variant="caption" color="text.secondary" sx={{ ml: 1 }}>
                    {item.trend === 'up' ? '上升' : item.trend === 'down' ? '下降' : '稳定'} {item.overallChange > 0 ? '+' : ''}{item.overallChange.toFixed(1)}%
                  </Typography>
                </Box>
              </Box>
            </Grid>
          ))}
        </Grid>
      </CardContent>
    </Card>
  );

  return (
    <Box>
      {/* 头部控制栏 */}
      <Card sx={{ mb: 3 }}>
        <CardContent>
          <Box display="flex" alignItems="center" justifyContent="space-between" mb={2}>
            <Box display="flex" alignItems="center">
              <TimelineIcon sx={{ mr: 1, fontSize: 32 }} />
              <Typography variant="h4">合规趋势图表</Typography>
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
                  <MenuItem value="line">折线图</MenuItem>
                  <MenuItem value="bar">柱状图</MenuItem>
                  <MenuItem value="area">面积图</MenuItem>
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
            <Grid item xs={12} md={6}>
              <Typography variant="subtitle1" gutterBottom>
                选择指标
              </Typography>
              <FormGroup row>
                {chartData.map((item) => (
                  <FormControlLabel
                    key={item.id}
                    control={
                      <Checkbox
                        checked={selectedMetrics.includes(item.id)}
                        onChange={(e) => {
                          if (e.target.checked) {
                            setSelectedMetrics([...selectedMetrics, item.id]);
                          } else {
                            setSelectedMetrics(selectedMetrics.filter(id => id !== item.id));
                          }
                        }}
                      />
                    }
                    label={item.name}
                  />
                ))}
              </FormGroup>
            </Grid>
            <Grid item xs={12} md={6}>
              <FormGroup row>
                <FormControlLabel
                  control={
                    <Checkbox
                      checked={showTargets}
                      onChange={(e) => setShowTargets(e.target.checked)}
                    />
                  }
                  label="显示目标"
                />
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
                      checked={showForecast}
                      onChange={(e) => setShowForecast(e.target.checked)}
                    />
                  }
                  label="显示预测"
                />
              </FormGroup>
            </Grid>
          </Grid>
        </CardContent>
      </Card>

      {/* 统计摘要 */}
      <SummaryStats />

      {/* 图表内容 */}
      {loading ? (
        <Box display="flex" justifyContent="center" py={4}>
          <CircularProgress />
        </Box>
      ) : (
        <Box>
          {filteredData.map((item) => (
            <Card key={item.id} sx={{ mb: 3 }}>
              <CardContent>
                {renderChart(item)}
              </CardContent>
            </Card>
          ))}
        </Box>
      )}

      {/* 详情对话框 */}
      <Dialog
        open={detailDialog}
        onClose={() => setDetailDialog(false)}
        maxWidth="md"
        fullWidth
      >
        <DialogTitle>
          <Box display="flex" alignItems="center">
            {selectedData && getChartIcon(selectedData.type)}
            <Typography sx={{ ml: 1 }}>{selectedData?.name}</Typography>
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
                    当前值
                  </Typography>
                  <Typography variant="h6">
                    {selectedData.data[selectedData.data.length - 1]?.value || 0}{selectedData.unit}
                  </Typography>
                </Grid>
                <Grid item xs={6}>
                  <Typography variant="subtitle2" color="text.secondary">
                    目标值
                  </Typography>
                  <Typography variant="h6">
                    {selectedData.target || 'N/A'}{selectedData.unit}
                  </Typography>
                </Grid>
                <Grid item xs={6}>
                  <Typography variant="subtitle2" color="text.secondary">
                    趋势
                  </Typography>
                  <Box display="flex" alignItems="center">
                    {getTrendIcon(selectedData.trend)}
                    <Typography variant="body2" sx={{ ml: 1 }}>
                      {selectedData.trend === 'up' ? '上升' : selectedData.trend === 'down' ? '下降' : '稳定'} {selectedData.overallChange > 0 ? '+' : ''}{selectedData.overallChange.toFixed(1)}%
                    </Typography>
                  </Box>
                </Grid>
                <Grid item xs={6}>
                  <Typography variant="subtitle2" color="text.secondary">
                    最后更新
                  </Typography>
                  <Typography variant="body2">
                    {format(new Date(selectedData.lastUpdated), 'yyyy-MM-dd HH:mm:ss', { locale: zhCN })}
                  </Typography>
                </Grid>
              </Grid>

              <Box mt={2}>
                <Typography variant="subtitle2" color="text.secondary" gutterBottom>
                  历史数据
                </Typography>
                <List dense>
                  {selectedData.data.map((point, index) => (
                    <ListItem key={index}>
                      <ListItemIcon>
                        {getStatusIcon(point.status)}
                      </ListItemIcon>
                      <ListItemText
                        primary={`${format(new Date(point.date), 'yyyy-MM-dd', { locale: zhCN })}: ${point.value}${selectedData.unit}`}
                        secondary={point.description}
                      />
                    </ListItem>
                  ))}
                </List>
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

export default ComplianceTrendChart;
