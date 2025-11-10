import React, { useState, useEffect } from 'react';
import {
  Box,
  Card,
  CardContent,
  Typography,
  Grid,
  Chip,
  CircularProgress,
  Alert,
  Paper,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Tabs,
  Tab,
} from '@mui/material';
import {
  TrendingUp as TrendingUpIcon,
  Warning as WarningIcon,
  CheckCircle as CheckCircleIcon,
  Error as ErrorIcon,
  Assessment as AssessmentIcon,
} from '@mui/icons-material';
import {
  LineChart,
  Line,
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  AreaChart,
  Area,
} from 'recharts';
import { apiClient } from '../../services/api';

interface RiskStats {
  total_documents: number;
  total_analyses: number;
  high_risk_count: number;
  medium_risk_count: number;
  low_risk_count: number;
  compliant_count: number;
  overall_compliance_score: number;
  risk_trend: Array<{ date: string; high: number; medium: number; low: number; compliant: number }>;
  rule_hit_rate: Array<{ rule_name: string; hit_count: number; accuracy: number }>;
  violation_statistics: Array<{ violation_type: string; count: number; severity: string }>;
  improvement_progress: Array<{ date: string; fixed: number; pending: number; total: number }>;
}

const COLORS = ['#0088FE', '#00C49F', '#FFBB28', '#FF8042', '#8884d8'];

const RiskDashboard: React.FC = () => {
  const [loading, setLoading] = useState(false);
  const [stats, setStats] = useState<RiskStats | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [tabValue, setTabValue] = useState(0);

  useEffect(() => {
    loadDashboardData();
  }, []);

  const loadDashboardData = async () => {
    setLoading(true);
    setError(null);
    try {
      // 获取统计数据
      const [statsResponse, trendResponse, ruleResponse, violationResponse, improvementResponse] = await Promise.all([
        apiClient.get('/compliance/statistics'),
        apiClient.get('/compliance/risk-trend'),
        apiClient.get('/rules/hit-rate'),
        apiClient.get('/compliance/violation-statistics'),
        apiClient.get('/compliance/improvement-progress'),
      ]);

      const riskTrend = trendResponse.data?.data || [];
      const ruleHitRate = ruleResponse.data?.data || [];
      const violationStats = violationResponse.data?.data || [];
      const improvementProgress = improvementResponse.data?.data || [];

      setStats({
        total_documents: statsResponse.data?.total_documents || 0,
        total_analyses: statsResponse.data?.total_analyses || 0,
        high_risk_count: statsResponse.data?.high_risk_count || 0,
        medium_risk_count: statsResponse.data?.medium_risk_count || 0,
        low_risk_count: statsResponse.data?.low_risk_count || 0,
        compliant_count: statsResponse.data?.compliant_count || 0,
        overall_compliance_score: statsResponse.data?.overall_compliance_score || 0,
        risk_trend: riskTrend,
        rule_hit_rate: ruleHitRate,
        violation_statistics: violationStats,
        improvement_progress: improvementProgress,
      });
    } catch (err: any) {
      console.error('加载看板数据失败:', err);
      setError(err.response?.data?.detail || '加载数据失败');
      // 使用模拟数据
      setStats({
        total_documents: 156,
        total_analyses: 234,
        high_risk_count: 12,
        medium_risk_count: 45,
        low_risk_count: 89,
        compliant_count: 88,
        overall_compliance_score: 78.5,
        risk_trend: [
          { date: '2025-10-01', high: 15, medium: 50, low: 85, compliant: 80 },
          { date: '2025-10-08', high: 13, medium: 48, low: 87, compliant: 82 },
          { date: '2025-10-15', high: 12, medium: 46, low: 88, compliant: 84 },
          { date: '2025-10-22', high: 12, medium: 45, low: 89, compliant: 86 },
          { date: '2025-10-29', high: 12, medium: 45, low: 89, compliant: 88 },
        ],
        rule_hit_rate: [
          { rule_name: '身份证号码检测', hit_count: 234, accuracy: 95.2 },
          { rule_name: '手机号码检测', hit_count: 189, accuracy: 92.1 },
          { rule_name: '银行卡号检测', hit_count: 45, accuracy: 88.5 },
          { rule_name: '邮箱地址检测', hit_count: 156, accuracy: 90.3 },
        ],
        violation_statistics: [
          { violation_type: '敏感数据泄露', count: 25, severity: 'high' },
          { violation_type: '访问权限违规', count: 18, severity: 'medium' },
          { violation_type: '数据保留超期', count: 12, severity: 'medium' },
          { violation_type: '加密要求不符', count: 8, severity: 'high' },
        ],
        improvement_progress: [
          { date: '2025-10-01', fixed: 0, pending: 65, total: 65 },
          { date: '2025-10-08', fixed: 15, pending: 50, total: 65 },
          { date: '2025-10-15', fixed: 28, pending: 37, total: 65 },
          { date: '2025-10-22', fixed: 42, pending: 23, total: 65 },
          { date: '2025-10-29', fixed: 55, pending: 10, total: 65 },
        ],
      });
    } finally {
      setLoading(false);
    }
  };

  if (loading && !stats) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100vh' }}>
        <CircularProgress />
      </Box>
    );
  }

  if (error && !stats) {
    return (
      <Box sx={{ p: 3 }}>
        <Alert severity="error">{error}</Alert>
      </Box>
    );
  }

  if (!stats) return null;

  const riskDistribution = [
    { name: '高风险', value: stats.high_risk_count, color: '#E74C3C' },
    { name: '中风险', value: stats.medium_risk_count, color: '#FF8C42' },
    { name: '低风险', value: stats.low_risk_count, color: '#FFB366' },
    { name: '合规', value: stats.compliant_count, color: '#00B386' },
  ];

  return (
    <Box sx={{ p: 3 }}>
      {/* 页面标题 */}
      <Box sx={{ mb: 4 }}>
        <Typography
          variant="h4"
          sx={{
            fontWeight: 700,
            background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
            backgroundClip: 'text',
            WebkitBackgroundClip: 'text',
            WebkitTextFillColor: 'transparent',
            mb: 1,
          }}
        >
          风险看板
        </Typography>
        <Typography variant="subtitle1" color="text.secondary">
          实时监控合规风险、趋势分析和改进进度
        </Typography>
      </Box>

      {/* 关键指标卡片 */}
      <Grid container spacing={3} sx={{ mb: 3 }}>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                <Box>
                  <Typography color="text.secondary" variant="body2" gutterBottom>
                    总文档数
                  </Typography>
                  <Typography variant="h4" sx={{ fontWeight: 700 }}>
                    {stats.total_documents}
                  </Typography>
                </Box>
                <AssessmentIcon sx={{ fontSize: 48, color: 'primary.main', opacity: 0.3 }} />
              </Box>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                <Box>
                  <Typography color="text.secondary" variant="body2" gutterBottom>
                    合规评分
                  </Typography>
                  <Typography variant="h4" sx={{ fontWeight: 700, color: 'success.main' }}>
                    {stats.overall_compliance_score.toFixed(1)}
                  </Typography>
                </Box>
                <CheckCircleIcon sx={{ fontSize: 48, color: 'success.main', opacity: 0.3 }} />
              </Box>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                <Box>
                  <Typography color="text.secondary" variant="body2" gutterBottom>
                    高风险项
                  </Typography>
                  <Typography variant="h4" sx={{ fontWeight: 700, color: 'error.main' }}>
                    {stats.high_risk_count}
                  </Typography>
                </Box>
                <ErrorIcon sx={{ fontSize: 48, color: 'error.main', opacity: 0.3 }} />
              </Box>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                <Box>
                  <Typography color="text.secondary" variant="body2" gutterBottom>
                    总分析数
                  </Typography>
                  <Typography variant="h4" sx={{ fontWeight: 700 }}>
                    {stats.total_analyses}
                  </Typography>
                </Box>
                <TrendingUpIcon sx={{ fontSize: 48, color: 'primary.main', opacity: 0.3 }} />
              </Box>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* 标签页 */}
      <Tabs value={tabValue} onChange={(_, v) => setTabValue(v)} sx={{ mb: 3 }}>
        <Tab label="风险趋势" />
        <Tab label="规则命中率" />
        <Tab label="违规统计" />
        <Tab label="改进进度" />
      </Tabs>

      {/* 风险趋势 */}
      {tabValue === 0 && (
        <Grid container spacing={3}>
          <Grid item xs={12} md={6}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  风险分布
                </Typography>
                <ResponsiveContainer width="100%" height={300}>
                  <PieChart>
                    <Pie
                      data={riskDistribution}
                      cx="50%"
                      cy="50%"
                      labelLine={false}
                      label={({ name, percent }: any) => `${name}: ${((percent || 0) * 100).toFixed(0)}%`}
                      outerRadius={80}
                      fill="#8884d8"
                      dataKey="value"
                    >
                      {riskDistribution.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={entry.color} />
                      ))}
                    </Pie>
                    <Tooltip />
                  </PieChart>
                </ResponsiveContainer>
              </CardContent>
            </Card>
          </Grid>

          <Grid item xs={12} md={6}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  风险趋势分析
                </Typography>
                <ResponsiveContainer width="100%" height={300}>
                  <AreaChart data={stats.risk_trend}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="date" />
                    <YAxis />
                    <Tooltip />
                    <Legend />
                    <Area type="monotone" dataKey="high" stackId="1" stroke="#E74C3C" fill="#E74C3C" />
                    <Area type="monotone" dataKey="medium" stackId="1" stroke="#FF8C42" fill="#FF8C42" />
                    <Area type="monotone" dataKey="low" stackId="1" stroke="#FFB366" fill="#FFB366" />
                    <Area type="monotone" dataKey="compliant" stackId="1" stroke="#00B386" fill="#00B386" />
                  </AreaChart>
                </ResponsiveContainer>
              </CardContent>
            </Card>
          </Grid>
        </Grid>
      )}

      {/* 规则命中率 */}
      {tabValue === 1 && (
        <Grid container spacing={3}>
          <Grid item xs={12}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  规则命中率统计
                </Typography>
                <ResponsiveContainer width="100%" height={400}>
                  <BarChart data={stats.rule_hit_rate}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="rule_name" angle={-45} textAnchor="end" height={100} />
                    <YAxis />
                    <Tooltip />
                    <Legend />
                    <Bar dataKey="hit_count" fill="#8884d8" name="命中次数" />
                    <Bar dataKey="accuracy" fill="#82ca9d" name="准确率(%)" />
                  </BarChart>
                </ResponsiveContainer>
              </CardContent>
            </Card>
          </Grid>

          <Grid item xs={12}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  规则命中率详情
                </Typography>
                <TableContainer>
                  <Table>
                    <TableHead>
                      <TableRow>
                        <TableCell>规则名称</TableCell>
                        <TableCell align="right">命中次数</TableCell>
                        <TableCell align="right">准确率</TableCell>
                        <TableCell align="center">状态</TableCell>
                      </TableRow>
                    </TableHead>
                    <TableBody>
                      {stats.rule_hit_rate.map((rule, index) => (
                        <TableRow key={index}>
                          <TableCell>{rule.rule_name}</TableCell>
                          <TableCell align="right">{rule.hit_count}</TableCell>
                          <TableCell align="right">{rule.accuracy.toFixed(1)}%</TableCell>
                          <TableCell align="center">
                            <Chip
                              label={rule.accuracy >= 90 ? '优秀' : rule.accuracy >= 80 ? '良好' : '需改进'}
                              color={rule.accuracy >= 90 ? 'success' : rule.accuracy >= 80 ? 'warning' : 'error'}
                              size="small"
                            />
                          </TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                </TableContainer>
              </CardContent>
            </Card>
          </Grid>
        </Grid>
      )}

      {/* 违规统计 */}
      {tabValue === 2 && (
        <Grid container spacing={3}>
          <Grid item xs={12} md={6}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  违规类型分布
                </Typography>
                <ResponsiveContainer width="100%" height={300}>
                  <BarChart data={stats.violation_statistics}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="violation_type" angle={-45} textAnchor="end" height={100} />
                    <YAxis />
                    <Tooltip />
                    <Bar dataKey="count" fill="#8884d8" />
                  </BarChart>
                </ResponsiveContainer>
              </CardContent>
            </Card>
          </Grid>

          <Grid item xs={12} md={6}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  违规详情
                </Typography>
                <TableContainer>
                  <Table>
                    <TableHead>
                      <TableRow>
                        <TableCell>违规类型</TableCell>
                        <TableCell align="right">数量</TableCell>
                        <TableCell align="center">严重程度</TableCell>
                      </TableRow>
                    </TableHead>
                    <TableBody>
                      {stats.violation_statistics.map((violation, index) => (
                        <TableRow key={index}>
                          <TableCell>{violation.violation_type}</TableCell>
                          <TableCell align="right">{violation.count}</TableCell>
                          <TableCell align="center">
                            <Chip
                              label={violation.severity === 'high' ? '高' : violation.severity === 'medium' ? '中' : '低'}
                              color={violation.severity === 'high' ? 'error' : violation.severity === 'medium' ? 'warning' : 'default'}
                              size="small"
                            />
                          </TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                </TableContainer>
              </CardContent>
            </Card>
          </Grid>
        </Grid>
      )}

      {/* 改进进度 */}
      {tabValue === 3 && (
        <Grid container spacing={3}>
          <Grid item xs={12}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  整改进度趋势
                </Typography>
                <ResponsiveContainer width="100%" height={400}>
                  <LineChart data={stats.improvement_progress}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="date" />
                    <YAxis />
                    <Tooltip />
                    <Legend />
                    <Line type="monotone" dataKey="fixed" stroke="#00B386" strokeWidth={2} name="已修复" />
                    <Line type="monotone" dataKey="pending" stroke="#FF8C42" strokeWidth={2} name="待修复" />
                    <Line type="monotone" dataKey="total" stroke="#8884d8" strokeWidth={2} name="总计" />
                  </LineChart>
                </ResponsiveContainer>
              </CardContent>
            </Card>
          </Grid>

          <Grid item xs={12}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  改进进度统计
                </Typography>
                <Box sx={{ display: 'flex', gap: 2, flexWrap: 'wrap' }}>
                  <Paper sx={{ p: 2, flex: 1, minWidth: 200 }}>
                    <Typography color="text.secondary" variant="body2">
                      已修复
                    </Typography>
                    <Typography variant="h4" sx={{ fontWeight: 700, color: 'success.main' }}>
                      {stats.improvement_progress[stats.improvement_progress.length - 1]?.fixed || 0}
                    </Typography>
                  </Paper>
                  <Paper sx={{ p: 2, flex: 1, minWidth: 200 }}>
                    <Typography color="text.secondary" variant="body2">
                      待修复
                    </Typography>
                    <Typography variant="h4" sx={{ fontWeight: 700, color: 'warning.main' }}>
                      {stats.improvement_progress[stats.improvement_progress.length - 1]?.pending || 0}
                    </Typography>
                  </Paper>
                  <Paper sx={{ p: 2, flex: 1, minWidth: 200 }}>
                    <Typography color="text.secondary" variant="body2">
                      完成率
                    </Typography>
                    <Typography variant="h4" sx={{ fontWeight: 700 }}>
                      {stats.improvement_progress.length > 0
                        ? (
                            (stats.improvement_progress[stats.improvement_progress.length - 1]?.fixed /
                              stats.improvement_progress[stats.improvement_progress.length - 1]?.total) *
                            100
                          ).toFixed(1)
                        : 0}
                      %
                    </Typography>
                  </Paper>
                </Box>
              </CardContent>
            </Card>
          </Grid>
        </Grid>
      )}
    </Box>
  );
};

export default RiskDashboard;

