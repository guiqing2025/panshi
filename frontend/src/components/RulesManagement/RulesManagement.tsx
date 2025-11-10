import React, { useState, useEffect } from 'react';
import {
  Box,
  Card,
  CardContent,
  Typography,
  Button,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
  IconButton,
  Chip,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
  Select,
  MenuItem,
  FormControl,
  InputLabel,
  Alert,
  CircularProgress,
  Tooltip,
  Tabs,
  Tab,
  Switch,
  FormControlLabel,
} from '@mui/material';
import {
  Add as AddIcon,
  Edit as EditIcon,
  Delete as DeleteIcon,
  Visibility as ViewIcon,
  Download as DownloadIcon,
  Upload as UploadIcon,
  History as HistoryIcon,
  Refresh as RefreshIcon,
  Code as CodeIcon,
  PlayArrow as PlayIcon,
  CheckCircle as CheckCircleIcon,
  Cancel as CancelIcon,
  Gavel as GavelIcon,
} from '@mui/icons-material';
import { apiClient } from '../../services/api';

interface ComplianceRule {
  id: string;
  rule_name: string;
  rule_type: string;
  field_pattern: string;
  risk_level: 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL';
  description: string;
  industry_type?: string;
  is_active: boolean;
  created_at: string;
  updated_at: string;
  approval_status?: 'PENDING' | 'APPROVED' | 'REJECTED';
  approval_comment?: string;
  approved_by?: string;
  approved_at?: string;
}

interface TabPanelProps {
  children?: React.ReactNode;
  index: number;
  value: number;
}

function TabPanel(props: TabPanelProps) {
  const { children, value, index, ...other } = props;
  return (
    <div
      role="tabpanel"
      hidden={value !== index}
      id={`rule-tabpanel-${index}`}
      aria-labelledby={`rule-tab-${index}`}
      {...other}
    >
      {value === index && <Box sx={{ p: 3 }}>{children}</Box>}
    </div>
  );
}

const RulesManagement: React.FC = () => {
  const [rules, setRules] = useState<ComplianceRule[]>([]);
  const [loading, setLoading] = useState(false);
  const [dialogOpen, setDialogOpen] = useState(false);
  const [viewDialogOpen, setViewDialogOpen] = useState(false);
  const [testDialogOpen, setTestDialogOpen] = useState(false);
  const [historyDialogOpen, setHistoryDialogOpen] = useState(false);
  const [approvalDialogOpen, setApprovalDialogOpen] = useState(false);
  const [selectedRule, setSelectedRule] = useState<ComplianceRule | null>(null);
  const [tabValue, setTabValue] = useState(0);
  const [approvalComment, setApprovalComment] = useState('');
  const [approving, setApproving] = useState(false);
  const [testContent, setTestContent] = useState('');
  const [testResult, setTestResult] = useState<any>(null);
  const [testing, setTesting] = useState(false);
  const [ruleHistory, setRuleHistory] = useState<any[]>([]);
  const [loadingHistory, setLoadingHistory] = useState(false);
  const [filter, setFilter] = useState({
    industry_type: '',
    is_active: undefined as boolean | undefined,
    rule_type: '',
  });

  // Form state
  const [formData, setFormData] = useState({
    rule_name: '',
    rule_type: 'DATA_PATTERN',
    field_pattern: '',
    risk_level: 'MEDIUM' as ComplianceRule['risk_level'],
    description: '',
    industry_type: '',
  });

  useEffect(() => {
    loadRules();
  }, [filter]);

  const loadRules = async () => {
    setLoading(true);
    try {
      const params: any = {};
      if (filter.industry_type) params.industry_type = filter.industry_type;
      if (filter.is_active !== undefined) params.is_active = filter.is_active;
      if (filter.rule_type) params.rule_type = filter.rule_type;

      const response = await apiClient.get('/rules', { params });
      setRules(response.data);
    } catch (error) {
      console.error('加载规则失败:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleCreateRule = async () => {
    try {
      await apiClient.post('/rules', formData);
      setDialogOpen(false);
      resetForm();
      loadRules();
    } catch (error) {
      console.error('创建规则失败:', error);
      alert('创建规则失败，请检查输入');
    }
  };

  const handleUpdateRule = async () => {
    if (!selectedRule) return;
    try {
      await apiClient.put(`/rules/${selectedRule.id}`, formData);
      setDialogOpen(false);
      resetForm();
      loadRules();
    } catch (error) {
      console.error('更新规则失败:', error);
      alert('更新规则失败');
    }
  };

  const handleDeleteRule = async (ruleId: string) => {
    if (!confirm('确定要删除这个规则吗？')) return;
    try {
      await apiClient.delete(`/rules/${ruleId}`);
      loadRules();
    } catch (error) {
      console.error('删除规则失败:', error);
      alert('删除规则失败');
    }
  };

  const handleToggleRule = async (ruleId: string) => {
    try {
      await apiClient.post(`/rules/${ruleId}/toggle`);
      loadRules();
    } catch (error) {
      console.error('切换规则状态失败:', error);
    }
  };

  const handleExportRules = async () => {
    try {
      const response = await apiClient.get('/rules/export', {
        responseType: 'blob',
      });
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `rules_${new Date().toISOString()}.json`);
      document.body.appendChild(link);
      link.click();
      link.remove();
    } catch (error) {
      console.error('导出规则失败:', error);
      alert('导出规则失败');
    }
  };

  const handleImportRules = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;

    try {
      const formData = new FormData();
      formData.append('file', file);
      await apiClient.post('/rules/import', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });
      alert('导入成功');
      loadRules();
    } catch (error) {
      console.error('导入规则失败:', error);
      alert('导入规则失败');
    }
  };

  const handleTestRule = async () => {
    if (!selectedRule || !testContent.trim()) return;
    
    setTesting(true);
    try {
      const response = await apiClient.post(`/rules/${selectedRule.id}/test`, {
        test_content: testContent,
      });
      setTestResult(response.data);
    } catch (error: any) {
      console.error('测试规则失败:', error);
      setTestResult({
        matched: false,
        error: error.response?.data?.detail || '测试失败',
      });
    } finally {
      setTesting(false);
    }
  };

  const handleLoadRuleHistory = async (ruleId: string) => {
    setLoadingHistory(true);
    setHistoryDialogOpen(true);
    try {
      const response = await apiClient.get(`/rules/${ruleId}/history`);
      setRuleHistory(response.data.history || []);
    } catch (error) {
      console.error('加载版本历史失败:', error);
      setRuleHistory([]);
    } finally {
      setLoadingHistory(false);
    }
  };

  const handleApproval = async (status: 'APPROVED' | 'REJECTED') => {
    if (!selectedRule) return;
    setApproving(true);
    try {
      await apiClient.post(`/rules/${selectedRule.id}/approval`, {
        status,
        comment: approvalComment,
      });
      setApprovalDialogOpen(false);
      setApprovalComment('');
      loadRules();
      alert(status === 'APPROVED' ? '规则已批准' : '规则已拒绝');
    } catch (error: any) {
      console.error('审批操作失败:', error);
      alert(error.response?.data?.detail || '审批操作失败');
    } finally {
      setApproving(false);
    }
  };

  const resetForm = () => {
    setFormData({
      rule_name: '',
      rule_type: 'DATA_PATTERN',
      field_pattern: '',
      risk_level: 'MEDIUM',
      description: '',
      industry_type: '',
    });
    setSelectedRule(null);
  };

  const openEditDialog = (rule: ComplianceRule) => {
    setSelectedRule(rule);
    setFormData({
      rule_name: rule.rule_name,
      rule_type: rule.rule_type,
      field_pattern: rule.field_pattern,
      risk_level: rule.risk_level,
      description: rule.description,
      industry_type: rule.industry_type || '',
    });
    setDialogOpen(true);
  };

  const openCreateDialog = () => {
    resetForm();
    setDialogOpen(true);
  };

  const getRiskLevelColor = (level: string) => {
    switch (level) {
      case 'LOW': return 'success';
      case 'MEDIUM': return 'warning';
      case 'HIGH': return 'error';
      case 'CRITICAL': return 'error';
      default: return 'default';
    }
  };

  const filteredRules = rules.filter((rule) => {
    if (filter.industry_type && rule.industry_type !== filter.industry_type) return false;
    if (filter.is_active !== undefined && rule.is_active !== filter.is_active) return false;
    if (filter.rule_type && rule.rule_type !== filter.rule_type) return false;
    return true;
  });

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
          合规规则管理
        </Typography>
        <Typography variant="subtitle1" color="text.secondary">
          管理数据合规规则，包括规则的创建、编辑、版本管理和导入导出
        </Typography>
      </Box>

      {/* 操作栏 */}
      <Card sx={{ mb: 3 }}>
        <CardContent>
          <Box sx={{ display: 'flex', gap: 2, alignItems: 'center', flexWrap: 'wrap' }}>
            <Button
              variant="contained"
              startIcon={<AddIcon />}
              onClick={openCreateDialog}
              sx={{
                background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
              }}
            >
              新建规则
            </Button>
            <Button
              variant="outlined"
              startIcon={<UploadIcon />}
              component="label"
            >
              导入规则
              <input
                type="file"
                hidden
                accept=".json,.csv"
                onChange={handleImportRules}
              />
            </Button>
            <Button
              variant="outlined"
              startIcon={<DownloadIcon />}
              onClick={handleExportRules}
            >
              导出规则
            </Button>
            <Button
              variant="outlined"
              startIcon={<RefreshIcon />}
              onClick={loadRules}
              disabled={loading}
            >
              刷新
            </Button>

            {/* 筛选器 */}
            <FormControl size="small" sx={{ minWidth: 150 }}>
              <InputLabel>行业类型</InputLabel>
              <Select
                value={filter.industry_type}
                label="行业类型"
                onChange={(e) => setFilter({ ...filter, industry_type: e.target.value })}
              >
                <MenuItem value="">全部</MenuItem>
                <MenuItem value="LAW_FIRM">律师事务所</MenuItem>
                <MenuItem value="FINANCE">金融</MenuItem>
                <MenuItem value="HEALTHCARE">医疗</MenuItem>
                <MenuItem value="EDUCATION">教育</MenuItem>
              </Select>
            </FormControl>

            <FormControl size="small" sx={{ minWidth: 120 }}>
              <InputLabel>状态</InputLabel>
              <Select
                value={filter.is_active === undefined ? '' : filter.is_active.toString()}
                label="状态"
                onChange={(e) =>
                  setFilter({
                    ...filter,
                    is_active: e.target.value === '' ? undefined : e.target.value === 'true',
                  })
                }
              >
                <MenuItem value="">全部</MenuItem>
                <MenuItem value="true">启用</MenuItem>
                <MenuItem value="false">禁用</MenuItem>
              </Select>
            </FormControl>
          </Box>
        </CardContent>
      </Card>

      {/* 规则列表 */}
      <Card>
        <CardContent>
          {loading ? (
            <Box sx={{ display: 'flex', justifyContent: 'center', p: 4 }}>
              <CircularProgress />
            </Box>
          ) : filteredRules.length === 0 ? (
            <Alert severity="info">暂无规则，请创建第一个规则</Alert>
          ) : (
            <TableContainer>
              <Table>
                <TableHead>
                  <TableRow>
                    <TableCell>规则名称</TableCell>
                    <TableCell>规则类型</TableCell>
                    <TableCell>风险等级</TableCell>
                    <TableCell>行业类型</TableCell>
                    <TableCell>状态</TableCell>
                    <TableCell>创建时间</TableCell>
                    <TableCell align="right">操作</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {filteredRules.map((rule) => (
                    <TableRow key={rule.id}>
                      <TableCell>
                        <Typography variant="body2" sx={{ fontWeight: 600 }}>
                          {rule.rule_name}
                        </Typography>
                      </TableCell>
                      <TableCell>
                        <Chip label={rule.rule_type} size="small" variant="outlined" />
                      </TableCell>
                      <TableCell>
                        <Chip
                          label={rule.risk_level}
                          color={getRiskLevelColor(rule.risk_level) as any}
                          size="small"
                        />
                      </TableCell>
                      <TableCell>{rule.industry_type || '-'}</TableCell>
                      <TableCell>
                        {rule.approval_status ? (
                          <Chip
                            label={
                              rule.approval_status === 'APPROVED'
                                ? '已批准'
                                : rule.approval_status === 'REJECTED'
                                ? '已拒绝'
                                : '待审批'
                            }
                            color={
                              rule.approval_status === 'APPROVED'
                                ? 'success'
                                : rule.approval_status === 'REJECTED'
                                ? 'error'
                                : 'warning'
                            }
                            size="small"
                          />
                        ) : (
                          <Chip label="无需审批" color="default" size="small" />
                        )}
                      </TableCell>
                      <TableCell>
                        <FormControlLabel
                          control={
                            <Switch
                              checked={rule.is_active}
                              onChange={() => handleToggleRule(rule.id)}
                              size="small"
                              disabled={rule.approval_status !== 'APPROVED'}
                            />
                          }
                          label={rule.is_active ? '启用' : '禁用'}
                        />
                      </TableCell>
                      <TableCell>
                        {new Date(rule.created_at).toLocaleDateString()}
                      </TableCell>
                      <TableCell align="right">
                        <Tooltip title="查看详情">
                          <IconButton
                            size="small"
                            onClick={() => {
                              setSelectedRule(rule);
                              setViewDialogOpen(true);
                            }}
                          >
                            <ViewIcon fontSize="small" />
                          </IconButton>
                        </Tooltip>
                        <Tooltip title="编辑">
                          <IconButton
                            size="small"
                            onClick={() => openEditDialog(rule)}
                          >
                            <EditIcon fontSize="small" />
                          </IconButton>
                        </Tooltip>
                        <Tooltip title="测试规则">
                          <IconButton
                            size="small"
                            color="primary"
                            onClick={() => {
                              setSelectedRule(rule);
                              setTestContent('');
                              setTestResult(null);
                              setTestDialogOpen(true);
                            }}
                          >
                            <PlayIcon fontSize="small" />
                          </IconButton>
                        </Tooltip>
                        <Tooltip title="版本历史">
                          <IconButton
                            size="small"
                            onClick={() => {
                              setSelectedRule(rule);
                              handleLoadRuleHistory(rule.id);
                            }}
                          >
                            <HistoryIcon fontSize="small" />
                          </IconButton>
                        </Tooltip>
                        {(rule.approval_status === 'PENDING' || !rule.approval_status) && (
                          <Tooltip title="审批">
                            <IconButton
                              size="small"
                              color="primary"
                              onClick={() => {
                                setSelectedRule(rule);
                                setApprovalComment('');
                                setApprovalDialogOpen(true);
                              }}
                            >
                              <GavelIcon fontSize="small" />
                            </IconButton>
                          </Tooltip>
                        )}
                        <Tooltip title="删除">
                          <IconButton
                            size="small"
                            color="error"
                            onClick={() => handleDeleteRule(rule.id)}
                          >
                            <DeleteIcon fontSize="small" />
                          </IconButton>
                        </Tooltip>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </TableContainer>
          )}
        </CardContent>
      </Card>

      {/* 创建/编辑对话框 */}
      <Dialog open={dialogOpen} onClose={() => setDialogOpen(false)} maxWidth="md" fullWidth>
        <DialogTitle>{selectedRule ? '编辑规则' : '新建规则'}</DialogTitle>
        <DialogContent>
          <Box sx={{ pt: 2, display: 'flex', flexDirection: 'column', gap: 2 }}>
            <TextField
              label="规则名称"
              fullWidth
              value={formData.rule_name}
              onChange={(e) => setFormData({ ...formData, rule_name: e.target.value })}
            />
            <FormControl fullWidth>
              <InputLabel>规则类型</InputLabel>
              <Select
                value={formData.rule_type}
                label="规则类型"
                onChange={(e) => setFormData({ ...formData, rule_type: e.target.value })}
              >
                <MenuItem value="DATA_PATTERN">数据模式</MenuItem>
                <MenuItem value="CONTENT_CHECK">内容检查</MenuItem>
                <MenuItem value="METADATA_VALIDATION">元数据验证</MenuItem>
              </Select>
            </FormControl>
            <TextField
              label="字段模式（正则表达式）"
              fullWidth
              value={formData.field_pattern}
              onChange={(e) => setFormData({ ...formData, field_pattern: e.target.value })}
              placeholder="例如: ^1[3-9]\d{9}$"
              helperText="使用正则表达式定义匹配模式"
            />
            <FormControl fullWidth>
              <InputLabel>风险等级</InputLabel>
              <Select
                value={formData.risk_level}
                label="风险等级"
                onChange={(e) =>
                  setFormData({ ...formData, risk_level: e.target.value as any })
                }
              >
                <MenuItem value="LOW">低</MenuItem>
                <MenuItem value="MEDIUM">中</MenuItem>
                <MenuItem value="HIGH">高</MenuItem>
                <MenuItem value="CRITICAL">严重</MenuItem>
              </Select>
            </FormControl>
            <FormControl fullWidth>
              <InputLabel>行业类型</InputLabel>
              <Select
                value={formData.industry_type}
                label="行业类型"
                onChange={(e) => setFormData({ ...formData, industry_type: e.target.value })}
              >
                <MenuItem value="">通用</MenuItem>
                <MenuItem value="LAW_FIRM">律师事务所</MenuItem>
                <MenuItem value="FINANCE">金融</MenuItem>
                <MenuItem value="HEALTHCARE">医疗</MenuItem>
                <MenuItem value="EDUCATION">教育</MenuItem>
              </Select>
            </FormControl>
            <TextField
              label="规则描述"
              fullWidth
              multiline
              rows={4}
              value={formData.description}
              onChange={(e) => setFormData({ ...formData, description: e.target.value })}
            />
          </Box>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setDialogOpen(false)}>取消</Button>
          <Button
            variant="contained"
            onClick={selectedRule ? handleUpdateRule : handleCreateRule}
          >
            {selectedRule ? '更新' : '创建'}
          </Button>
        </DialogActions>
      </Dialog>

      {/* 查看详情对话框 */}
      <Dialog
        open={viewDialogOpen}
        onClose={() => setViewDialogOpen(false)}
        maxWidth="md"
        fullWidth
      >
        <DialogTitle>规则详情</DialogTitle>
        <DialogContent>
          {selectedRule && (
            <Box sx={{ pt: 2, display: 'flex', flexDirection: 'column', gap: 2 }}>
              <Box>
                <Typography variant="subtitle2" color="text.secondary">
                  规则名称
                </Typography>
                <Typography variant="body1">{selectedRule.rule_name}</Typography>
              </Box>
              <Box>
                <Typography variant="subtitle2" color="text.secondary">
                  规则类型
                </Typography>
                <Chip label={selectedRule.rule_type} size="small" />
              </Box>
              <Box>
                <Typography variant="subtitle2" color="text.secondary">
                  字段模式
                </Typography>
                <Typography
                  variant="body1"
                  sx={{
                    fontFamily: 'monospace',
                    bgcolor: 'grey.100',
                    p: 1,
                    borderRadius: 1,
                  }}
                >
                  {selectedRule.field_pattern}
                </Typography>
              </Box>
              <Box>
                <Typography variant="subtitle2" color="text.secondary">
                  风险等级
                </Typography>
                <Chip
                  label={selectedRule.risk_level}
                  color={getRiskLevelColor(selectedRule.risk_level) as any}
                />
              </Box>
              <Box>
                <Typography variant="subtitle2" color="text.secondary">
                  规则描述
                </Typography>
                <Typography variant="body1">{selectedRule.description}</Typography>
              </Box>
              <Box>
                <Typography variant="subtitle2" color="text.secondary">
                  创建时间
                </Typography>
                <Typography variant="body1">
                  {new Date(selectedRule.created_at).toLocaleString()}
                </Typography>
              </Box>
            </Box>
          )}
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setViewDialogOpen(false)}>关闭</Button>
        </DialogActions>
      </Dialog>

      {/* 规则测试对话框 */}
      <Dialog open={testDialogOpen} onClose={() => setTestDialogOpen(false)} maxWidth="md" fullWidth>
        <DialogTitle>测试规则</DialogTitle>
        <DialogContent>
          {selectedRule && (
            <Box sx={{ pt: 2, display: 'flex', flexDirection: 'column', gap: 2 }}>
              <Box>
                <Typography variant="subtitle2" color="text.secondary" gutterBottom>
                  规则名称
                </Typography>
                <Typography variant="body1">{selectedRule.rule_name}</Typography>
              </Box>
              <Box>
                <Typography variant="subtitle2" color="text.secondary" gutterBottom>
                  匹配模式
                </Typography>
                <Typography
                  variant="body1"
                  sx={{
                    fontFamily: 'monospace',
                    bgcolor: 'grey.100',
                    p: 1,
                    borderRadius: 1,
                  }}
                >
                  {selectedRule.field_pattern}
                </Typography>
              </Box>
              <TextField
                label="测试内容"
                fullWidth
                multiline
                rows={6}
                value={testContent}
                onChange={(e) => setTestContent(e.target.value)}
                placeholder="请输入要测试的文本内容..."
              />
              {testResult && (
                <Box sx={{ mt: 2 }}>
                  <Typography variant="subtitle2" gutterBottom>
                    测试结果
                  </Typography>
                  <Paper sx={{ p: 2, bgcolor: testResult.matched ? 'error.light' : 'success.light' }}>
                    <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 1 }}>
                      <Typography variant="body1" sx={{ fontWeight: 600 }}>
                        {testResult.matched ? '✓ 匹配成功' : '✗ 未匹配'}
                      </Typography>
                      {testResult.match_count !== undefined && (
                        <Chip
                          label={`匹配 ${testResult.match_count} 次`}
                          size="small"
                          color={testResult.matched ? 'error' : 'default'}
                        />
                      )}
                    </Box>
                    {testResult.error && (
                      <Alert severity="error" sx={{ mt: 1 }}>
                        {testResult.error}
                      </Alert>
                    )}
                    {testResult.matches && testResult.matches.length > 0 && (
                      <Box sx={{ mt: 2 }}>
                        <Typography variant="caption" color="text.secondary">
                          匹配到的内容：
                        </Typography>
                        <Box sx={{ mt: 1 }}>
                          {testResult.matches.map((match: string, idx: number) => (
                            <Chip
                              key={idx}
                              label={match}
                              size="small"
                              sx={{ mr: 0.5, mb: 0.5 }}
                            />
                          ))}
                        </Box>
                      </Box>
                    )}
                  </Paper>
                </Box>
              )}
            </Box>
          )}
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setTestDialogOpen(false)}>关闭</Button>
          <Button
            variant="contained"
            onClick={handleTestRule}
            disabled={!testContent.trim() || testing}
            startIcon={testing ? <CircularProgress size={16} /> : <PlayIcon />}
          >
            测试
          </Button>
        </DialogActions>
      </Dialog>

      {/* 版本历史对话框 */}
      <Dialog
        open={historyDialogOpen}
        onClose={() => setHistoryDialogOpen(false)}
        maxWidth="md"
        fullWidth
      >
        <DialogTitle>规则版本历史</DialogTitle>
        <DialogContent>
          {selectedRule && (
            <Box sx={{ pt: 2 }}>
              {loadingHistory ? (
                <Box sx={{ display: 'flex', justifyContent: 'center', p: 4 }}>
                  <CircularProgress />
                </Box>
              ) : ruleHistory.length === 0 ? (
                <Alert severity="info">暂无版本历史记录</Alert>
              ) : (
                <TableContainer>
                  <Table size="small">
                    <TableHead>
                      <TableRow>
                        <TableCell>版本</TableCell>
                        <TableCell>操作</TableCell>
                        <TableCell>操作人</TableCell>
                        <TableCell>时间</TableCell>
                        <TableCell>变更内容</TableCell>
                      </TableRow>
                    </TableHead>
                    <TableBody>
                      {ruleHistory.map((history, idx) => (
                        <TableRow key={idx}>
                          <TableCell>v{history.version || idx + 1}</TableCell>
                          <TableCell>
                            <Chip label={history.action || 'unknown'} size="small" />
                          </TableCell>
                          <TableCell>{history.user || '-'}</TableCell>
                          <TableCell>
                            {history.timestamp
                              ? new Date(history.timestamp).toLocaleString()
                              : '-'}
                          </TableCell>
                          <TableCell>{history.changes || '-'}</TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                </TableContainer>
              )}
            </Box>
          )}
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setHistoryDialogOpen(false)}>关闭</Button>
        </DialogActions>
      </Dialog>

      {/* 审批对话框 */}
      <Dialog open={approvalDialogOpen} onClose={() => setApprovalDialogOpen(false)} maxWidth="md" fullWidth>
        <DialogTitle>规则审批</DialogTitle>
        <DialogContent>
          {selectedRule && (
            <Box sx={{ pt: 2, display: 'flex', flexDirection: 'column', gap: 2 }}>
              <Box>
                <Typography variant="subtitle2" color="text.secondary" gutterBottom>
                  规则名称
                </Typography>
                <Typography variant="body1">{selectedRule.rule_name}</Typography>
              </Box>
              <Box>
                <Typography variant="subtitle2" color="text.secondary" gutterBottom>
                  规则类型
                </Typography>
                <Chip label={selectedRule.rule_type} size="small" />
              </Box>
              <Box>
                <Typography variant="subtitle2" color="text.secondary" gutterBottom>
                  风险等级
                </Typography>
                <Chip
                  label={selectedRule.risk_level}
                  color={getRiskLevelColor(selectedRule.risk_level) as any}
                  size="small"
                />
              </Box>
              <TextField
                label="审批意见"
                fullWidth
                multiline
                rows={4}
                value={approvalComment}
                onChange={(e) => setApprovalComment(e.target.value)}
                placeholder="请输入审批意见..."
                helperText="拒绝时必须填写审批意见"
              />
            </Box>
          )}
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setApprovalDialogOpen(false)}>取消</Button>
          <Button
            variant="contained"
            color="error"
            startIcon={<CancelIcon />}
            onClick={() => handleApproval('REJECTED')}
            disabled={approving || !approvalComment.trim()}
          >
            {approving ? '处理中...' : '拒绝'}
          </Button>
          <Button
            variant="contained"
            color="success"
            startIcon={<CheckCircleIcon />}
            onClick={() => handleApproval('APPROVED')}
            disabled={approving}
          >
            {approving ? '处理中...' : '批准'}
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
};

export default RulesManagement;

