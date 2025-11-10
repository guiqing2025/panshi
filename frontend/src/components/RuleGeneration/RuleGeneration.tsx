import React, { useState } from 'react';
import {
  Box,
  Card,
  CardContent,
  Typography,
  Button,
  TextField,
  Alert,
  CircularProgress,
  Paper,
  Grid,
  Chip,
  List,
  ListItem,
  ListItemText,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Select,
  MenuItem,
  FormControl,
  InputLabel,
  Tabs as MuiTabs,
  Tab as MuiTab,
  Divider,
  TextareaAutosize,
} from '@mui/material';
import {
  AutoAwesome as AutoAwesomeIcon,
  PlayArrow as PlayIcon,
  CheckCircle as CheckCircleIcon,
  Code as CodeIcon,
  Verified as VerifiedIcon,
  BugReport as BugReportIcon,
  Gavel as GavelIcon,
} from '@mui/icons-material';
import { apiClient } from '../../services/api';

interface GeneratedRule {
  rule_name: string;
  rule_type: string;
  field_pattern: string;
  risk_level: string;
  description: string;
  confidence: number;
  expression_type?: string;
  expression?: string;
  review_status?: 'PENDING' | 'APPROVED' | 'REJECTED';
  review_comment?: string;
}

const RuleGeneration: React.FC = () => {
  const [knowledgeGraphId, setKnowledgeGraphId] = useState('');
  const [documentText, setDocumentText] = useState('');
  const [generating, setGenerating] = useState(false);
  const [generatedRules, setGeneratedRules] = useState<GeneratedRule[]>([]);
  const [selectedRule, setSelectedRule] = useState<GeneratedRule | null>(null);
  const [dialogOpen, setDialogOpen] = useState(false);
  const [tabValue, setTabValue] = useState(0);
  const [expressionResult, setExpressionResult] = useState<any>(null);
  const [validating, setValidating] = useState(false);
  const [validationResult, setValidationResult] = useState<any>(null);
  const [testCases, setTestCases] = useState<string>('');
  const [testing, setTesting] = useState(false);
  const [testResult, setTestResult] = useState<any>(null);
  const [reviewComment, setReviewComment] = useState('');
  const [reviewing, setReviewing] = useState(false);

  const handleGenerate = async () => {
    if (!knowledgeGraphId && !documentText.trim()) {
      alert('请提供知识图谱ID或文档内容');
      return;
    }

    setGenerating(true);
    try {
      const requestData: any = {};
      if (knowledgeGraphId) {
        requestData.knowledge_graph_id = knowledgeGraphId;
      } else {
        requestData.document_text = documentText;
      }

      const response = await apiClient.post('/rule-generation/generate', requestData);
      setGeneratedRules(response.data.rules || []);
    } catch (error: any) {
      console.error('生成规则失败:', error);
      alert(error.response?.data?.detail || '生成规则失败');
    } finally {
      setGenerating(false);
    }
  };

  const handleUseRule = async (rule: GeneratedRule) => {
    try {
      await apiClient.post('/rules', rule);
      alert('规则已添加到规则库');
    } catch (error: any) {
      console.error('添加规则失败:', error);
      alert('添加规则失败');
    }
  };

  const handleConvertToExpression = async (rule: GeneratedRule) => {
    setValidating(true);
    try {
      const response = await apiClient.post('/rule-generation/convert', {
        name: rule.rule_name,
        type: rule.rule_type,
        condition: rule.description,
        trigger: rule.field_pattern,
        constraint: rule.field_pattern,
        suggestion: rule.description,
      });
      setExpressionResult(response.data);
      setTabValue(1); // 切换到表达式预览标签
    } catch (error: any) {
      console.error('转换表达式失败:', error);
      alert(error.response?.data?.detail || '转换表达式失败');
    } finally {
      setValidating(false);
    }
  };

  const handleValidateExpression = async () => {
    if (!expressionResult) {
      alert('请先转换表达式');
      return;
    }
    setValidating(true);
    try {
      const response = await apiClient.post('/rule-generation/validate', {
        expression_type: expressionResult.expression_type,
        expression: expressionResult.expression,
      });
      setValidationResult(response.data);
      setTabValue(2); // 切换到语法校验标签
    } catch (error: any) {
      console.error('验证表达式失败:', error);
      alert(error.response?.data?.detail || '验证表达式失败');
    } finally {
      setValidating(false);
    }
  };

  const handleTestRule = async (rule: GeneratedRule) => {
    if (!testCases.trim()) {
      alert('请输入测试用例（每行一个）');
      return;
    }
    setTesting(true);
    try {
      const cases = testCases.split('\n').filter(c => c.trim());
      const response = await apiClient.post('/rule-generation/test', {
        rule: {
          rule_name: rule.rule_name,
          rule_type: rule.rule_type,
          field_pattern: rule.field_pattern,
          risk_level: rule.risk_level,
          description: rule.description,
        },
        test_cases: cases,
      });
      setTestResult(response.data);
      setTabValue(3); // 切换到规则测试标签
    } catch (error: any) {
      console.error('测试规则失败:', error);
      alert(error.response?.data?.detail || '测试规则失败');
    } finally {
      setTesting(false);
    }
  };

  const handleReviewRule = async (rule: GeneratedRule, action: 'APPROVE' | 'REJECT') => {
    if (action === 'REJECT' && !reviewComment.trim()) {
      alert('拒绝时请输入审核意见');
      return;
    }
    setReviewing(true);
    try {
      // 更新规则状态
      const updatedRule: GeneratedRule = {
        ...rule,
        review_status: (action === 'APPROVE' ? 'APPROVED' : 'REJECTED') as 'APPROVED' | 'REJECTED',
      };
      setGeneratedRules(generatedRules.map(r => r.rule_name === rule.rule_name ? updatedRule : r));
      alert(action === 'APPROVE' ? '规则已批准' : '规则已拒绝');
      setReviewComment('');
      setTabValue(4); // 切换到人工复核标签
    } catch (error: any) {
      console.error('审核规则失败:', error);
      alert('审核规则失败');
    } finally {
      setReviewing(false);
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
          规则自动生成
        </Typography>
        <Typography variant="subtitle1" color="text.secondary">
          基于知识图谱和AI技术自动生成合规规则
        </Typography>
      </Box>

      <Grid container spacing={3}>
        {/* 左侧：输入 */}
        <Grid item xs={12} md={4}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                生成规则
              </Typography>
              <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2, mt: 2 }}>
                <TextField
                  label="知识图谱ID（可选）"
                  fullWidth
                  value={knowledgeGraphId}
                  onChange={(e) => setKnowledgeGraphId(e.target.value)}
                  placeholder="输入知识图谱ID"
                />
                <TextField
                  label="文档内容"
                  multiline
                  rows={8}
                  fullWidth
                  value={documentText}
                  onChange={(e) => setDocumentText(e.target.value)}
                  placeholder="或输入文档内容，系统将基于内容生成规则..."
                />
                <Button
                  variant="contained"
                  fullWidth
                  startIcon={<PlayIcon />}
                  onClick={handleGenerate}
                  disabled={generating}
                  sx={{
                    background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
                  }}
                >
                  {generating ? '生成中...' : '生成规则'}
                </Button>
              </Box>
            </CardContent>
          </Card>
        </Grid>

        {/* 右侧：生成结果 */}
        <Grid item xs={12} md={8}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                生成的规则
              </Typography>
              {generating ? (
                <Box sx={{ display: 'flex', justifyContent: 'center', p: 4 }}>
                  <CircularProgress />
                </Box>
              ) : generatedRules.length === 0 ? (
                <Alert severity="info">请生成规则</Alert>
              ) : (
                <List>
                  {generatedRules.map((rule, index) => (
                    <Paper key={index} sx={{ p: 2, mb: 2 }}>
                      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'start', mb: 1 }}>
                        <Typography variant="subtitle1" sx={{ fontWeight: 600 }}>
                          {rule.rule_name}
                        </Typography>
                        <Chip
                          label={`置信度: ${(rule.confidence * 100).toFixed(0)}%`}
                          color={rule.confidence > 0.8 ? 'success' : rule.confidence > 0.6 ? 'warning' : 'default'}
                          size="small"
                        />
                      </Box>
                      <Typography variant="body2" color="text.secondary" sx={{ mb: 1 }}>
                        {rule.description}
                      </Typography>
                      <Box sx={{ display: 'flex', gap: 1, mb: 1 }}>
                        <Chip label={rule.rule_type} size="small" variant="outlined" />
                        <Chip label={rule.risk_level} size="small" />
                      </Box>
                      <Typography
                        variant="body2"
                        sx={{
                          fontFamily: 'monospace',
                          bgcolor: 'grey.100',
                          p: 1,
                          borderRadius: 1,
                          mb: 1,
                        }}
                      >
                        {rule.field_pattern}
                      </Typography>
                      <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap' }}>
                        <Button
                          size="small"
                          variant="outlined"
                          onClick={() => {
                            setSelectedRule(rule);
                            setDialogOpen(true);
                            setTabValue(0);
                          }}
                        >
                          查看详情
                        </Button>
                        <Button
                          size="small"
                          variant="outlined"
                          startIcon={<CodeIcon />}
                          onClick={() => {
                            setSelectedRule(rule);
                            setDialogOpen(true);
                            handleConvertToExpression(rule);
                          }}
                          disabled={validating}
                        >
                          表达式化
                        </Button>
                        <Button
                          size="small"
                          variant="outlined"
                          startIcon={<BugReportIcon />}
                          onClick={() => {
                            setSelectedRule(rule);
                            setDialogOpen(true);
                            setTabValue(3);
                          }}
                        >
                          测试规则
                        </Button>
                        <Button
                          size="small"
                          variant="outlined"
                          startIcon={<GavelIcon />}
                          onClick={() => {
                            setSelectedRule(rule);
                            setDialogOpen(true);
                            setTabValue(4);
                          }}
                        >
                          人工复核
                        </Button>
                        <Button
                          size="small"
                          variant="contained"
                          startIcon={<CheckCircleIcon />}
                          onClick={() => handleUseRule(rule)}
                          disabled={rule.review_status !== 'APPROVED'}
                        >
                          使用规则
                        </Button>
                      </Box>
                    </Paper>
                  ))}
                </List>
              )}
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* 规则详情对话框 */}
      <Dialog
        open={dialogOpen}
        onClose={() => setDialogOpen(false)}
        maxWidth="lg"
        fullWidth
      >
        <DialogTitle>
          <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <Typography variant="h6">规则详情与处理</Typography>
            {selectedRule?.review_status && (
              <Chip
                label={
                  selectedRule.review_status === 'APPROVED'
                    ? '已批准'
                    : selectedRule.review_status === 'REJECTED'
                    ? '已拒绝'
                    : '待审核'
                }
                color={
                  selectedRule.review_status === 'APPROVED'
                    ? 'success'
                    : selectedRule.review_status === 'REJECTED'
                    ? 'error'
                    : 'default'
                }
              />
            )}
          </Box>
        </DialogTitle>
        <DialogContent>
          {selectedRule && (
            <Box sx={{ pt: 2 }}>
              <MuiTabs value={tabValue} onChange={(_, v) => setTabValue(v)} sx={{ mb: 2 }}>
                <MuiTab label="基本信息" icon={<CheckCircleIcon />} iconPosition="start" />
                <MuiTab label="表达式预览" icon={<CodeIcon />} iconPosition="start" />
                <MuiTab label="语法校验" icon={<VerifiedIcon />} iconPosition="start" />
                <MuiTab label="规则测试" icon={<BugReportIcon />} iconPosition="start" />
                <MuiTab label="人工复核" icon={<GavelIcon />} iconPosition="start" />
              </MuiTabs>

              {/* 基本信息标签 */}
              {tabValue === 0 && (
                <Box>
                  <Box sx={{ mb: 2 }}>
                    <Typography variant="subtitle2" color="text.secondary">
                      规则名称
                    </Typography>
                    <Typography variant="body1">{selectedRule.rule_name}</Typography>
                  </Box>
                  <Box sx={{ mb: 2 }}>
                    <Typography variant="subtitle2" color="text.secondary">
                      规则类型
                    </Typography>
                    <Chip label={selectedRule.rule_type} />
                  </Box>
                  <Box sx={{ mb: 2 }}>
                    <Typography variant="subtitle2" color="text.secondary">
                      字段模式
                    </Typography>
                    <Typography
                      variant="body1"
                      sx={{
                        fontFamily: 'monospace',
                        bgcolor: 'grey.100',
                        p: 2,
                        borderRadius: 1,
                      }}
                    >
                      {selectedRule.field_pattern}
                    </Typography>
                  </Box>
                  <Box sx={{ mb: 2 }}>
                    <Typography variant="subtitle2" color="text.secondary">
                      描述
                    </Typography>
                    <Typography variant="body1">{selectedRule.description}</Typography>
                  </Box>
                  <Box sx={{ mb: 2 }}>
                    <Typography variant="subtitle2" color="text.secondary">
                      置信度
                    </Typography>
                    <Chip
                      label={`${(selectedRule.confidence * 100).toFixed(0)}%`}
                      color={selectedRule.confidence > 0.8 ? 'success' : 'default'}
                    />
                  </Box>
                </Box>
              )}

              {/* 表达式预览标签 */}
              {tabValue === 1 && (
                <Box>
                  <Box sx={{ mb: 2, display: 'flex', gap: 2 }}>
                    <Button
                      variant="contained"
                      startIcon={<CodeIcon />}
                      onClick={() => handleConvertToExpression(selectedRule)}
                      disabled={validating}
                    >
                      {validating ? '转换中...' : '转换为表达式'}
                    </Button>
                  </Box>
                  {expressionResult ? (
                    <Box>
                      <Box sx={{ mb: 2 }}>
                        <Typography variant="subtitle2" color="text.secondary" gutterBottom>
                          表达式类型
                        </Typography>
                        <Chip label={expressionResult.expression_type || 'regex'} />
                      </Box>
                      <Box sx={{ mb: 2 }}>
                        <Typography variant="subtitle2" color="text.secondary" gutterBottom>
                          表达式内容
                        </Typography>
                        <Paper
                          sx={{
                            p: 2,
                            bgcolor: 'grey.100',
                            fontFamily: 'monospace',
                            whiteSpace: 'pre-wrap',
                            wordBreak: 'break-all',
                          }}
                        >
                          {expressionResult.expression || '无表达式'}
                        </Paper>
                      </Box>
                      <Button
                        variant="outlined"
                        startIcon={<VerifiedIcon />}
                        onClick={handleValidateExpression}
                        disabled={validating || !expressionResult}
                      >
                        验证语法
                      </Button>
                    </Box>
                  ) : (
                    <Alert severity="info">请先转换为表达式</Alert>
                  )}
                </Box>
              )}

              {/* 语法校验标签 */}
              {tabValue === 2 && (
                <Box>
                  {validationResult ? (
                    <Box>
                      <Alert
                        severity={validationResult.valid ? 'success' : 'error'}
                        sx={{ mb: 2 }}
                      >
                        {validationResult.message || (validationResult.valid ? '表达式有效' : '表达式无效')}
                      </Alert>
                      {validationResult.valid && (
                        <Button
                          variant="outlined"
                          startIcon={<BugReportIcon />}
                          onClick={() => setTabValue(3)}
                        >
                          继续测试规则
                        </Button>
                      )}
                    </Box>
                  ) : (
                    <Alert severity="info">请先转换并验证表达式</Alert>
                  )}
                </Box>
              )}

              {/* 规则测试标签 */}
              {tabValue === 3 && (
                <Box>
                  <Box sx={{ mb: 2 }}>
                    <Typography variant="subtitle2" color="text.secondary" gutterBottom>
                      测试用例（每行一个）
                    </Typography>
                    <TextField
                      fullWidth
                      multiline
                      rows={6}
                      value={testCases}
                      onChange={(e) => setTestCases(e.target.value)}
                      placeholder="请输入测试用例，每行一个..."
                      sx={{ fontFamily: 'monospace' }}
                    />
                  </Box>
                  <Button
                    variant="contained"
                    startIcon={<BugReportIcon />}
                    onClick={() => handleTestRule(selectedRule)}
                    disabled={testing || !testCases.trim()}
                    sx={{ mb: 2 }}
                  >
                    {testing ? '测试中...' : '开始测试'}
                  </Button>
                  {testResult && (
                    <Box>
                      <Divider sx={{ my: 2 }} />
                      <Typography variant="subtitle2" gutterBottom>
                        测试结果
                      </Typography>
                      <Box sx={{ mb: 2 }}>
                        <Chip
                          label={`总用例: ${testResult.total_cases || 0}`}
                          sx={{ mr: 1 }}
                        />
                        <Chip
                          label={`匹配: ${testResult.matched_cases || 0}`}
                          color="success"
                          sx={{ mr: 1 }}
                        />
                        <Chip
                          label={`准确率: ${((testResult.accuracy || 0) * 100).toFixed(1)}%`}
                          color={testResult.accuracy > 0.8 ? 'success' : 'warning'}
                        />
                      </Box>
                      {testResult.results && testResult.results.length > 0 && (
                        <List>
                          {testResult.results.map((r: any, idx: number) => (
                            <ListItem key={idx}>
                              <ListItemText
                                primary={
                                  <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                                    <Chip
                                      label={r.matched ? '✓ 匹配' : '✗ 未匹配'}
                                      size="small"
                                      color={r.matched ? 'success' : 'default'}
                                    />
                                    <Typography variant="body2">{r.test_case}</Typography>
                                    {r.match_count !== undefined && (
                                      <Chip
                                        label={`${r.match_count}次`}
                                        size="small"
                                        variant="outlined"
                                      />
                                    )}
                                    {r.error && (
                                      <Chip label={r.error} size="small" color="error" />
                                    )}
                                  </Box>
                                }
                              />
                            </ListItem>
                          ))}
                        </List>
                      )}
                    </Box>
                  )}
                </Box>
              )}

              {/* 人工复核标签 */}
              {tabValue === 4 && (
                <Box>
                  <Box sx={{ mb: 2 }}>
                    <Typography variant="subtitle2" color="text.secondary" gutterBottom>
                      审核意见
                    </Typography>
                    <TextField
                      fullWidth
                      multiline
                      rows={4}
                      value={reviewComment}
                      onChange={(e) => setReviewComment(e.target.value)}
                      placeholder="请输入审核意见..."
                    />
                  </Box>
                  <Box sx={{ display: 'flex', gap: 2 }}>
                    <Button
                      variant="contained"
                      color="success"
                      startIcon={<CheckCircleIcon />}
                      onClick={() => handleReviewRule(selectedRule, 'APPROVE')}
                      disabled={reviewing}
                    >
                      {reviewing ? '处理中...' : '批准'}
                    </Button>
                    <Button
                      variant="contained"
                      color="error"
                      startIcon={<GavelIcon />}
                      onClick={() => handleReviewRule(selectedRule, 'REJECT')}
                      disabled={reviewing || !reviewComment.trim()}
                    >
                      {reviewing ? '处理中...' : '拒绝'}
                    </Button>
                  </Box>
                  {selectedRule.review_status && (
                    <Box sx={{ mt: 2 }}>
                      <Alert
                        severity={
                          selectedRule.review_status === 'APPROVED'
                            ? 'success'
                            : selectedRule.review_status === 'REJECTED'
                            ? 'error'
                            : 'info'
                        }
                      >
                        {selectedRule.review_status === 'APPROVED'
                          ? '规则已批准'
                          : selectedRule.review_status === 'REJECTED'
                          ? `规则已拒绝: ${selectedRule.review_comment || ''}`
                          : '规则待审核'}
                      </Alert>
                    </Box>
                  )}
                </Box>
              )}
            </Box>
          )}
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setDialogOpen(false)}>关闭</Button>
          {selectedRule && tabValue === 0 && (
            <Button
              variant="contained"
              onClick={() => {
                handleUseRule(selectedRule);
                setDialogOpen(false);
              }}
              disabled={selectedRule.review_status !== 'APPROVED'}
            >
              使用规则
            </Button>
          )}
        </DialogActions>
      </Dialog>
    </Box>
  );
};

export default RuleGeneration;

