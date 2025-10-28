import React, { useState, useEffect } from 'react';
import {
  Box,
  Typography,
  Card,
  CardContent,
  Grid,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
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
  TableContainer,
  Table,
  TableHead,
  TableRow,
  TableCell,
  TableBody
} from '@mui/material';
import {
  TrendingUp,
  TrendingDown,
  Assessment,
  GetApp,
  Refresh as RefreshIcon,
  Settings,
  Info,
  Download as DownloadIcon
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
  RadarChart,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  Radar,
  LineChart,
  Line
} from 'recharts';
interface IndustryData {
  industry: string;
  complianceRate: number;
  riskScore: number;
  violationCount: number;
  trend: 'up' | 'down' | 'stable';
  benchmark: number;
  performance: 'excellent' | 'good' | 'average' | 'poor';
}

interface IndustryComparisonChartProps {
  data?: IndustryData[];
  loading?: boolean;
  error?: string;
  onRefresh?: () => void;
  onExport?: (format: 'pdf' | 'excel' | 'image') => void;
}

const IndustryComparisonChart: React.FC<IndustryComparisonChartProps> = ({
  data = [],
  loading = false,
  error,
  onRefresh,
  onExport
}) => {
  const [selectedMetric, setSelectedMetric] = useState<string>('complianceRate');
  const [selectedIndustries, setSelectedIndustries] = useState<string[]>([]);
  const [chartType, setChartType] = useState<'bar' | 'pie' | 'radar' | 'line'>('bar');
  const [timeRange, setTimeRange] = useState<string>('12months');

  // 模拟数据
  const mockData: IndustryData[] = [
    {
      industry: '金融业',
      complianceRate: 95.2,
      riskScore: 2.1,
      violationCount: 3,
      trend: 'up',
      benchmark: 92.0,
      performance: 'excellent'
    },
    {
      industry: '制造业',
      complianceRate: 88.7,
      riskScore: 3.8,
      violationCount: 12,
      trend: 'stable',
      benchmark: 85.0,
      performance: 'good'
    },
    {
      industry: '医疗健康',
      complianceRate: 91.5,
      riskScore: 2.9,
      violationCount: 7,
      trend: 'up',
      benchmark: 90.0,
      performance: 'excellent'
    },
    {
      industry: '教育',
      complianceRate: 82.3,
      riskScore: 4.2,
      violationCount: 18,
      trend: 'down',
      benchmark: 88.0,
      performance: 'average'
    },
    {
      industry: '零售业',
      complianceRate: 79.8,
      riskScore: 5.1,
      violationCount: 25,
      trend: 'down',
      benchmark: 82.0,
      performance: 'poor'
    },
    {
      industry: '科技',
      complianceRate: 89.4,
      riskScore: 3.2,
      violationCount: 9,
      trend: 'up',
      benchmark: 87.0,
      performance: 'good'
    }
  ];

  const displayData = data.length > 0 ? data : mockData;
  const filteredData = selectedIndustries.length > 0 
    ? displayData.filter(item => selectedIndustries.includes(item.industry))
    : displayData;

  const metrics = [
    { value: 'complianceRate', label: '合规率', unit: '%' },
    { value: 'riskScore', label: '风险评分', unit: '' },
    { value: 'violationCount', label: '违规次数', unit: '次' }
  ];

  const performanceColors = {
    excellent: '#4caf50',
    good: '#8bc34a',
    average: '#ff9800',
    poor: '#f44336'
  };

  const trendIcons = {
    up: <TrendingUp color="success" />,
    down: <TrendingDown color="error" />,
    stable: <Assessment color="info" />
  };

  const renderChart = () => {
    const chartData = filteredData.map(item => ({
      name: item.industry,
      value: item[selectedMetric as keyof IndustryData] as number,
      benchmark: item.benchmark,
      performance: item.performance,
      trend: item.trend
    }));

    switch (chartType) {
      case 'bar':
        return (
          <ResponsiveContainer width="100%" height={400}>
            <BarChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" />
              <YAxis />
              <RechartsTooltip 
                formatter={(value: any, name: string) => [
                  `${value}${metrics.find(m => m.value === selectedMetric)?.unit}`,
                  metrics.find(m => m.value === selectedMetric)?.label
                ]}
              />
              <Legend />
              <Bar dataKey="value" fill="#1976d2" />
              <Bar dataKey="benchmark" fill="#ff9800" />
            </BarChart>
          </ResponsiveContainer>
        );

      case 'pie':
        return (
          <ResponsiveContainer width="100%" height={400}>
            <PieChart>
              <Pie
                data={chartData}
                cx="50%"
                cy="50%"
                labelLine={false}
                label={({ name, value }) => `${name}: ${value}${metrics.find(m => m.value === selectedMetric)?.unit}`}
                outerRadius={120}
                fill="#8884d8"
                dataKey="value"
              >
                {chartData.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={performanceColors[entry.performance as keyof typeof performanceColors]} />
                ))}
              </Pie>
              <RechartsTooltip />
            </PieChart>
          </ResponsiveContainer>
        );

      case 'radar':
        return (
          <ResponsiveContainer width="100%" height={400}>
            <RadarChart data={chartData}>
              <PolarGrid />
              <PolarAngleAxis dataKey="name" />
              <PolarRadiusAxis />
              <Radar
                name={metrics.find(m => m.value === selectedMetric)?.label}
                dataKey="value"
                stroke="#1976d2"
                fill="#1976d2"
                fillOpacity={0.3}
              />
            </RadarChart>
          </ResponsiveContainer>
        );

      case 'line':
        return (
          <ResponsiveContainer width="100%" height={400}>
            <LineChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" />
              <YAxis />
              <RechartsTooltip />
              <Legend />
              <Line type="monotone" dataKey="value" stroke="#1976d2" strokeWidth={2} />
              <Line type="monotone" dataKey="benchmark" stroke="#ff9800" strokeWidth={2} />
            </LineChart>
          </ResponsiveContainer>
        );

      default:
        return null;
    }
  };

  const handleIndustryToggle = (industry: string) => {
    setSelectedIndustries(prev => 
      prev.includes(industry) 
        ? prev.filter(i => i !== industry)
        : [...prev, industry]
    );
  };

  const getPerformanceColor = (performance: string) => {
    return performanceColors[performance as keyof typeof performanceColors] || '#757575';
  };

  if (loading) {
    return (
      <Card>
        <CardContent>
          <Box display="flex" justifyContent="center" alignItems="center" minHeight={400}>
            <CircularProgress />
          </Box>
        </CardContent>
      </Card>
    );
  }

  if (error) {
    return (
      <Card>
        <CardContent>
          <Alert severity="error" action={
            <IconButton color="inherit" size="small" onClick={onRefresh}>
              <RefreshIcon />
            </IconButton>
          }>
            {error}
          </Alert>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card>
      <CardContent>
        <Box display="flex" justifyContent="space-between" alignItems="center" mb={3}>
          <Typography variant="h6" component="h2">
            行业对比分析
          </Typography>
          <Box>
            <IconButton onClick={onRefresh} size="small">
              <RefreshIcon />
            </IconButton>
            <IconButton onClick={() => onExport?.('image')} size="small">
              <DownloadIcon />
            </IconButton>
          </Box>
        </Box>

        {/* 控制面板 */}
        <Grid container spacing={2} mb={3}>
          <Grid item xs={12} sm={6} md={3}>
            <FormControl fullWidth size="small">
              <InputLabel>指标选择</InputLabel>
              <Select
                value={selectedMetric}
                onChange={(e) => setSelectedMetric(e.target.value)}
                label="指标选择"
              >
                {metrics.map(metric => (
                  <MenuItem key={metric.value} value={metric.value}>
                    {metric.label}
                  </MenuItem>
                ))}
              </Select>
            </FormControl>
          </Grid>
          <Grid item xs={12} sm={6} md={3}>
            <FormControl fullWidth size="small">
              <InputLabel>图表类型</InputLabel>
              <Select
                value={chartType}
                onChange={(e) => setChartType(e.target.value as any)}
                label="图表类型"
              >
                <MenuItem value="bar">柱状图</MenuItem>
                <MenuItem value="pie">饼图</MenuItem>
                <MenuItem value="radar">雷达图</MenuItem>
                <MenuItem value="line">折线图</MenuItem>
              </Select>
            </FormControl>
          </Grid>
          <Grid item xs={12} sm={6} md={3}>
            <FormControl fullWidth size="small">
              <InputLabel>时间范围</InputLabel>
              <Select
                value={timeRange}
                onChange={(e) => setTimeRange(e.target.value)}
                label="时间范围"
              >
                <MenuItem value="3months">近3个月</MenuItem>
                <MenuItem value="6months">近6个月</MenuItem>
                <MenuItem value="12months">近12个月</MenuItem>
                <MenuItem value="24months">近24个月</MenuItem>
              </Select>
            </FormControl>
          </Grid>
          <Grid item xs={12} sm={6} md={3}>
            <FormControl fullWidth size="small">
              <InputLabel>行业筛选</InputLabel>
              <Select
                multiple
                value={selectedIndustries}
                onChange={(e) => setSelectedIndustries(e.target.value as string[])}
                label="行业筛选"
                renderValue={(selected) => (
                  <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 0.5 }}>
                    {(selected as string[]).map((value) => (
                      <Chip key={value} label={value} size="small" />
                    ))}
                  </Box>
                )}
              >
                {displayData.map(industry => (
                  <MenuItem key={industry.industry} value={industry.industry}>
                    {industry.industry}
                  </MenuItem>
                ))}
              </Select>
            </FormControl>
          </Grid>
        </Grid>

        {/* 行业选择器 */}
        <Box mb={3}>
          <Typography variant="subtitle2" gutterBottom>
            选择对比行业：
          </Typography>
          <Box display="flex" flexWrap="wrap" gap={1}>
            {displayData.map(industry => (
              <Chip
                key={industry.industry}
                label={industry.industry}
                onClick={() => handleIndustryToggle(industry.industry)}
                color={selectedIndustries.includes(industry.industry) ? 'primary' : 'default'}
                variant={selectedIndustries.includes(industry.industry) ? 'filled' : 'outlined'}
                style={{
                  backgroundColor: selectedIndustries.includes(industry.industry) 
                    ? undefined 
                    : getPerformanceColor(industry.performance)
                }}
              />
            ))}
          </Box>
        </Box>

        {/* 图表 */}
        <Box mb={3}>
          {renderChart()}
        </Box>

        {/* 详细对比表格 */}
        <Typography variant="h6" gutterBottom>
          详细对比数据
        </Typography>
        <TableContainer component={Paper}>
          <Table>
            <TableHead>
              <TableRow>
                <TableCell>行业</TableCell>
                <TableCell align="right">合规率</TableCell>
                <TableCell align="right">风险评分</TableCell>
                <TableCell align="right">违规次数</TableCell>
                <TableCell align="right">基准值</TableCell>
                <TableCell align="center">趋势</TableCell>
                <TableCell align="center">表现</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {filteredData.map((industry, index) => (
                <TableRow key={index}>
                  <TableCell component="th" scope="row">
                    {industry.industry}
                  </TableCell>
                  <TableCell align="right">
                    {industry.complianceRate}%
                  </TableCell>
                  <TableCell align="right">
                    {industry.riskScore}
                  </TableCell>
                  <TableCell align="right">
                    {industry.violationCount}
                  </TableCell>
                  <TableCell align="right">
                    {industry.benchmark}%
                  </TableCell>
                  <TableCell align="center">
                    <Tooltip title={industry.trend === 'up' ? '上升' : industry.trend === 'down' ? '下降' : '稳定'}>
                      {trendIcons[industry.trend]}
                    </Tooltip>
                  </TableCell>
                  <TableCell align="center">
                    <Chip
                      label={industry.performance === 'excellent' ? '优秀' : 
                             industry.performance === 'good' ? '良好' :
                             industry.performance === 'average' ? '一般' : '较差'}
                      size="small"
                      style={{ backgroundColor: getPerformanceColor(industry.performance) }}
                    />
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </TableContainer>

        {/* 导出选项 */}
        <Box mt={3} display="flex" gap={2}>
          <IconButton 
            onClick={() => onExport?.('pdf')}
            color="primary"
            title="导出PDF"
          >
            <DownloadIcon />
          </IconButton>
          <IconButton 
            onClick={() => onExport?.('excel')}
            color="primary"
            title="导出Excel"
          >
            <DownloadIcon />
          </IconButton>
          <IconButton 
            onClick={() => onExport?.('image')}
            color="primary"
            title="导出图片"
          >
            <DownloadIcon />
          </IconButton>
        </Box>
      </CardContent>
    </Card>
  );
};

export default IndustryComparisonChart;
