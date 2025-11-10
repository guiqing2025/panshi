import React, { useState, useEffect } from 'react';
import {
  Box,
  Card,
  CardContent,
  Typography,
  TextField,
  Button,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
  Chip,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  CircularProgress,
  Alert,
  Grid,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Tabs,
  Tab,
} from '@mui/material';
import {
  Timeline,
  TimelineItem,
  TimelineSeparator,
  TimelineConnector,
  TimelineContent,
  TimelineDot,
} from '@mui/lab';
import {
  Search as SearchIcon,
  FilterList as FilterIcon,
  Download as DownloadIcon,
  Visibility as ViewIcon,
  Timeline as TimelineIcon,
  History as HistoryIcon,
  Assessment as AssessmentIcon,
} from '@mui/icons-material';
import { apiClient } from '../../services/api';

interface AuditLog {
  id: string;
  event_type: string;
  user_id: string;
  user_name: string;
  timestamp: string;
  action: string;
  resource_type: string;
  resource_id?: string;
  severity: string;
  status: string;
  outcome: string;
  success: boolean;
  details: any;
  trace_id?: string;
  metadata?: any;
}

interface TraceFlow {
  trace_id: string;
  events: AuditLog[];
  start_time: string;
  end_time: string;
  duration: number;
  status: string;
}

const AuditTrace: React.FC = () => {
  const [loading, setLoading] = useState(false);
  const [auditLogs, setAuditLogs] = useState<AuditLog[]>([]);
  const [traceFlow, setTraceFlow] = useState<TraceFlow | null>(null);
  const [traceDialogOpen, setTraceDialogOpen] = useState(false);
  const [selectedLog, setSelectedLog] = useState<AuditLog | null>(null);
  const [detailDialogOpen, setDetailDialogOpen] = useState(false);
  const [tabValue, setTabValue] = useState(0);
  
  // 筛选条件
  const [filters, setFilters] = useState({
    event_type: '',
    severity: '',
    status: '',
    user_id: '',
    start_date: '',
    end_date: '',
    trace_id: '',
  });

  useEffect(() => {
    loadAuditLogs();
  }, []);

  const loadAuditLogs = async () => {
    setLoading(true);
    try {
      const params: any = {};
      if (filters.event_type) params.event_type = filters.event_type;
      if (filters.severity) params.severity = filters.severity;
      if (filters.status) params.status = filters.status;
      if (filters.user_id) params.user_id = filters.user_id;
      if (filters.start_date) params.start_date = filters.start_date;
      if (filters.end_date) params.end_date = filters.end_date;
      if (filters.trace_id) params.trace_id = filters.trace_id;

      const response = await apiClient.get('/enhanced-audit/logs', { params });
      setAuditLogs(response.data?.data || response.data || []);
    } catch (err: any) {
      console.error('加载审计日志失败:', err);
      // 使用模拟数据
      setAuditLogs([
        {
          id: '1',
          event_type: 'COMPLIANCE_ANALYSIS',
          user_id: 'user1',
          user_name: '张三',
          timestamp: '2025-11-06T10:30:00Z',
          action: '执行合规分析',
          resource_type: 'document',
          resource_id: 'doc123',
          severity: 'medium',
          status: 'completed',
          outcome: 'success',
          success: true,
          details: { document_id: 'doc123', risk_score: 75 },
          trace_id: 'trace-001',
        },
        {
          id: '2',
          event_type: 'RULE_GENERATION',
          user_id: 'user1',
          user_name: '张三',
          timestamp: '2025-11-06T10:35:00Z',
          action: '生成规则',
          resource_type: 'rule',
          resource_id: 'rule456',
          severity: 'low',
          status: 'completed',
          outcome: 'success',
          success: true,
          details: { rule_id: 'rule456', rule_name: '身份证号码检测' },
          trace_id: 'trace-001',
        },
        {
          id: '3',
          event_type: 'KNOWLEDGE_RETRIEVAL',
          user_id: 'user1',
          user_name: '张三',
          timestamp: '2025-11-06T10:32:00Z',
          action: '检索知识库',
          resource_type: 'knowledge',
          severity: 'low',
          status: 'completed',
          outcome: 'success',
          success: true,
          details: { query: '数据合规', results_count: 5 },
          trace_id: 'trace-001',
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const handleSearch = () => {
    loadAuditLogs();
  };

  const handleViewTrace = async (traceId: string) => {
    setLoading(true);
    try {
      const response = await apiClient.get(`/enhanced-audit/trace/${traceId}`);
      setTraceFlow(response.data);
      setTraceDialogOpen(true);
    } catch (err: any) {
      console.error('加载追溯流程失败:', err);
      // 使用模拟数据
      const logs = auditLogs.filter(log => log.trace_id === traceId);
      setTraceFlow({
        trace_id: traceId,
        events: logs,
        start_time: logs[0]?.timestamp || '',
        end_time: logs[logs.length - 1]?.timestamp || '',
        duration: 300,
        status: 'completed',
      });
      setTraceDialogOpen(true);
    } finally {
      setLoading(false);
    }
  };

  const handleViewDetail = (log: AuditLog) => {
    setSelectedLog(log);
    setDetailDialogOpen(true);
  };

  const handleExport = async () => {
    try {
      const response = await apiClient.post('/enhanced-audit/export', {
        start_date: filters.start_date,
        end_date: filters.end_date,
        event_types: filters.event_type ? [filters.event_type] : undefined,
        user_id: filters.user_id,
        format: 'json',
      });

      const blob = new Blob([JSON.stringify(response.data, null, 2)], { type: 'application/json' });
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `audit_logs_${new Date().toISOString().split('T')[0]}.json`);
      document.body.appendChild(link);
      link.click();
      link.remove();
    } catch (err: any) {
      console.error('导出审计日志失败:', err);
      alert('导出失败');
    }
  };

  const getSeverityColor = (severity: string) => {
    switch (severity.toLowerCase()) {
      case 'high':
      case 'critical':
        return 'error';
      case 'medium':
        return 'warning';
      case 'low':
        return 'info';
      default:
        return 'default';
    }
  };

  const getStatusColor = (status: string) => {
    switch (status.toLowerCase()) {
      case 'completed':
      case 'success':
        return 'success';
      case 'failed':
      case 'error':
        return 'error';
      case 'pending':
        return 'warning';
      default:
        return 'default';
    }
  };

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
          审计回溯
        </Typography>
        <Typography variant="subtitle1" color="text.secondary">
          全流程审计日志记录、追溯查询和效果评估
        </Typography>
      </Box>

      {/* 标签页 */}
      <Tabs value={tabValue} onChange={(_, v) => setTabValue(v)} sx={{ mb: 3 }}>
        <Tab label="审计日志" icon={<HistoryIcon />} iconPosition="start" />
        <Tab label="流程追溯" icon={<TimelineIcon />} iconPosition="start" />
        <Tab label="效果评估" icon={<AssessmentIcon />} iconPosition="start" />
      </Tabs>

      {/* 审计日志标签 */}
      {tabValue === 0 && (
        <>
          {/* 筛选条件 */}
          <Card sx={{ mb: 3 }}>
            <CardContent>
              <Grid container spacing={2}>
                <Grid item xs={12} md={3}>
                  <FormControl fullWidth>
                    <InputLabel>事件类型</InputLabel>
                    <Select
                      value={filters.event_type}
                      label="事件类型"
                      onChange={(e) => setFilters({ ...filters, event_type: e.target.value })}
                    >
                      <MenuItem value="">全部</MenuItem>
                      <MenuItem value="COMPLIANCE_ANALYSIS">合规分析</MenuItem>
                      <MenuItem value="RULE_GENERATION">规则生成</MenuItem>
                      <MenuItem value="KNOWLEDGE_RETRIEVAL">知识库检索</MenuItem>
                      <MenuItem value="LLM_INFERENCE">LLM推理</MenuItem>
                      <MenuItem value="GRAPH_BUILD">图谱构建</MenuItem>
                      <MenuItem value="RULE_EXECUTION">规则执行</MenuItem>
                    </Select>
                  </FormControl>
                </Grid>
                <Grid item xs={12} md={3}>
                  <FormControl fullWidth>
                    <InputLabel>严重程度</InputLabel>
                    <Select
                      value={filters.severity}
                      label="严重程度"
                      onChange={(e) => setFilters({ ...filters, severity: e.target.value })}
                    >
                      <MenuItem value="">全部</MenuItem>
                      <MenuItem value="high">高</MenuItem>
                      <MenuItem value="medium">中</MenuItem>
                      <MenuItem value="low">低</MenuItem>
                    </Select>
                  </FormControl>
                </Grid>
                <Grid item xs={12} md={3}>
                  <TextField
                    fullWidth
                    label="追溯ID"
                    value={filters.trace_id}
                    onChange={(e) => setFilters({ ...filters, trace_id: e.target.value })}
                    placeholder="输入追溯ID"
                  />
                </Grid>
                <Grid item xs={12} md={3}>
                  <Box sx={{ display: 'flex', gap: 1 }}>
                    <Button variant="contained" startIcon={<SearchIcon />} onClick={handleSearch}>
                      搜索
                    </Button>
                    <Button variant="outlined" startIcon={<DownloadIcon />} onClick={handleExport}>
                      导出
                    </Button>
                  </Box>
                </Grid>
                <Grid item xs={12} md={4}>
                  <TextField
                    fullWidth
                    type="date"
                    label="开始日期"
                    value={filters.start_date}
                    onChange={(e) => setFilters({ ...filters, start_date: e.target.value })}
                    InputLabelProps={{ shrink: true }}
                  />
                </Grid>
                <Grid item xs={12} md={4}>
                  <TextField
                    fullWidth
                    type="date"
                    label="结束日期"
                    value={filters.end_date}
                    onChange={(e) => setFilters({ ...filters, end_date: e.target.value })}
                    InputLabelProps={{ shrink: true }}
                  />
                </Grid>
              </Grid>
            </CardContent>
          </Card>

          {/* 审计日志列表 */}
          <Card>
            <CardContent>
              {loading ? (
                <Box sx={{ display: 'flex', justifyContent: 'center', p: 4 }}>
                  <CircularProgress />
                </Box>
              ) : auditLogs.length === 0 ? (
                <Alert severity="info">暂无审计日志</Alert>
              ) : (
                <TableContainer>
                  <Table>
                    <TableHead>
                      <TableRow>
                        <TableCell>时间</TableCell>
                        <TableCell>事件类型</TableCell>
                        <TableCell>操作</TableCell>
                        <TableCell>操作人</TableCell>
                        <TableCell>严重程度</TableCell>
                        <TableCell>状态</TableCell>
                        <TableCell>结果</TableCell>
                        <TableCell align="right">操作</TableCell>
                      </TableRow>
                    </TableHead>
                    <TableBody>
                      {auditLogs.map((log) => (
                        <TableRow key={log.id}>
                          <TableCell>{new Date(log.timestamp).toLocaleString('zh-CN')}</TableCell>
                          <TableCell>{log.event_type}</TableCell>
                          <TableCell>{log.action}</TableCell>
                          <TableCell>{log.user_name}</TableCell>
                          <TableCell>
                            <Chip label={log.severity} color={getSeverityColor(log.severity)} size="small" />
                          </TableCell>
                          <TableCell>
                            <Chip label={log.status} color={getStatusColor(log.status)} size="small" />
                          </TableCell>
                          <TableCell>
                            <Chip
                              label={log.outcome}
                              color={log.success ? 'success' : 'error'}
                              size="small"
                            />
                          </TableCell>
                          <TableCell align="right">
                            <Box sx={{ display: 'flex', gap: 1, justifyContent: 'flex-end' }}>
                              <Button
                                size="small"
                                startIcon={<ViewIcon />}
                                onClick={() => handleViewDetail(log)}
                              >
                                详情
                              </Button>
                              {log.trace_id && (
                                <Button
                                  size="small"
                                  startIcon={<TimelineIcon />}
                                  onClick={() => handleViewTrace(log.trace_id!)}
                                >
                                  追溯
                                </Button>
                              )}
                            </Box>
                          </TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                </TableContainer>
              )}
            </CardContent>
          </Card>
        </>
      )}

      {/* 流程追溯标签 */}
      {tabValue === 1 && (
        <Card>
          <CardContent>
            <Box sx={{ mb: 3 }}>
              <TextField
                fullWidth
                label="追溯ID"
                value={filters.trace_id}
                onChange={(e) => setFilters({ ...filters, trace_id: e.target.value })}
                placeholder="输入追溯ID以查询完整流程"
                sx={{ mb: 2 }}
              />
              <Button variant="contained" startIcon={<SearchIcon />} onClick={() => filters.trace_id && handleViewTrace(filters.trace_id)}>
                查询流程
              </Button>
            </Box>
            <Alert severity="info">
              输入追溯ID可以查看从LLM推理到规则上线的完整流程，包括知识库检索、图谱构建、规则生成、人工复核等所有关键节点。
            </Alert>
          </CardContent>
        </Card>
      )}

      {/* 效果评估标签 */}
      {tabValue === 2 && (
        <Card>
          <CardContent>
            <Typography variant="h6" gutterBottom>
              规则效果评估
            </Typography>
            <Alert severity="info">
              规则效果评估功能正在开发中，将包括规则命中率、准确率、误报率等指标的统计和分析。
            </Alert>
          </CardContent>
        </Card>
      )}

      {/* 追溯流程对话框 */}
      <Dialog open={traceDialogOpen} onClose={() => setTraceDialogOpen(false)} maxWidth="md" fullWidth>
        <DialogTitle>流程追溯 - {traceFlow?.trace_id}</DialogTitle>
        <DialogContent>
          {traceFlow && (
            <Box sx={{ pt: 2 }}>
              <Box sx={{ mb: 2 }}>
                <Typography variant="body2" color="text.secondary">
                  开始时间: {new Date(traceFlow.start_time).toLocaleString('zh-CN')}
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  结束时间: {new Date(traceFlow.end_time).toLocaleString('zh-CN')}
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  总耗时: {traceFlow.duration}秒
                </Typography>
              </Box>
              <Timeline>
                {traceFlow.events.map((event, index) => (
                  <TimelineItem key={event.id}>
                    <TimelineSeparator>
                      <TimelineDot color={event.success ? 'success' : 'error'}>
                        {index + 1}
                      </TimelineDot>
                      {index < traceFlow.events.length - 1 && <TimelineConnector />}
                    </TimelineSeparator>
                    <TimelineContent>
                      <Typography variant="subtitle1">{event.action}</Typography>
                      <Typography variant="body2" color="text.secondary">
                        {event.event_type} - {new Date(event.timestamp).toLocaleString('zh-CN')}
                      </Typography>
                      <Typography variant="body2" color="text.secondary">
                        操作人: {event.user_name} | 状态: {event.status} | 结果: {event.outcome}
                      </Typography>
                    </TimelineContent>
                  </TimelineItem>
                ))}
              </Timeline>
            </Box>
          )}
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setTraceDialogOpen(false)}>关闭</Button>
        </DialogActions>
      </Dialog>

      {/* 日志详情对话框 */}
      <Dialog open={detailDialogOpen} onClose={() => setDetailDialogOpen(false)} maxWidth="md" fullWidth>
        <DialogTitle>审计日志详情</DialogTitle>
        <DialogContent>
          {selectedLog && (
            <Box sx={{ pt: 2 }}>
              <Grid container spacing={2}>
                <Grid item xs={6}>
                  <Typography variant="subtitle2" color="text.secondary">
                    事件ID
                  </Typography>
                  <Typography variant="body1">{selectedLog.id}</Typography>
                </Grid>
                <Grid item xs={6}>
                  <Typography variant="subtitle2" color="text.secondary">
                    时间
                  </Typography>
                  <Typography variant="body1">
                    {new Date(selectedLog.timestamp).toLocaleString('zh-CN')}
                  </Typography>
                </Grid>
                <Grid item xs={6}>
                  <Typography variant="subtitle2" color="text.secondary">
                    事件类型
                  </Typography>
                  <Typography variant="body1">{selectedLog.event_type}</Typography>
                </Grid>
                <Grid item xs={6}>
                  <Typography variant="subtitle2" color="text.secondary">
                    操作
                  </Typography>
                  <Typography variant="body1">{selectedLog.action}</Typography>
                </Grid>
                <Grid item xs={6}>
                  <Typography variant="subtitle2" color="text.secondary">
                    操作人
                  </Typography>
                  <Typography variant="body1">{selectedLog.user_name}</Typography>
                </Grid>
                <Grid item xs={6}>
                  <Typography variant="subtitle2" color="text.secondary">
                    资源类型
                  </Typography>
                  <Typography variant="body1">{selectedLog.resource_type}</Typography>
                </Grid>
                <Grid item xs={12}>
                  <Typography variant="subtitle2" color="text.secondary">
                    详情
                  </Typography>
                  <Paper sx={{ p: 2, bgcolor: 'grey.50', fontFamily: 'monospace', fontSize: '0.875rem' }}>
                    <pre>{JSON.stringify(selectedLog.details, null, 2)}</pre>
                  </Paper>
                </Grid>
              </Grid>
            </Box>
          )}
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setDetailDialogOpen(false)}>关闭</Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
};

export default AuditTrace;

