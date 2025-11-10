import React, { useState, useEffect } from 'react';
import {
  Box,
  Card,
  CardContent,
  Typography,
  Button,
  TextField,
  Select,
  MenuItem,
  FormControl,
  InputLabel,
  Alert,
  CircularProgress,
  Chip,
  Paper,
  Grid,
  List,
  ListItem,
  ListItemText,
  LinearProgress,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Tabs,
  Tab,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Accordion,
  AccordionSummary,
  AccordionDetails,
} from '@mui/material';
import {
  PlayArrow as PlayIcon,
  Assessment as AssessmentIcon,
  Download as DownloadIcon,
  History as HistoryIcon,
  ExpandMore as ExpandMoreIcon,
  Warning as WarningIcon,
  CheckCircle as CheckCircleIcon,
  Error as ErrorIcon,
} from '@mui/icons-material';
import { apiClient } from '../../services/api';

interface ComplianceAnalysis {
  analysis_id: string;
  risk_score: number;
  risk_level: 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL';
  compliance_status: 'COMPLIANT' | 'NON_COMPLIANT' | 'PARTIAL';
  violations: Array<{
    rule_name: string;
    severity: string;
    description: string;
    location?: string;
  }>;
  recommendations: string[];
  sensitive_data: Array<{
    type: string;
    value: string;
    location?: string;
  }>;
  analysis_summary: string;
  created_at: string;
}

interface Document {
  id: string;
  name: string;
  type: string;
}

const ComplianceAnalysis: React.FC = () => {
  const [documents, setDocuments] = useState<Document[]>([]);
  const [analyses, setAnalyses] = useState<ComplianceAnalysis[]>([]);
  const [loading, setLoading] = useState(false);
  const [analyzing, setAnalyzing] = useState(false);
  const [selectedDocument, setSelectedDocument] = useState<string>('');
  const [documentContent, setDocumentContent] = useState('');
  const [analysisType, setAnalysisType] = useState('FULL');
  const [industryType, setIndustryType] = useState('');
  const [currentAnalysis, setCurrentAnalysis] = useState<ComplianceAnalysis | null>(null);
  const [tabValue, setTabValue] = useState(0);
  const [resultDialogOpen, setResultDialogOpen] = useState(false);

  useEffect(() => {
    loadDocuments();
    loadAnalysisHistory();
  }, []);

  const loadDocuments = async () => {
    try {
      const response = await apiClient.get('/documents/');
      setDocuments(response.data);
    } catch (error) {
      console.error('加载文档失败:', error);
    }
  };

  const loadAnalysisHistory = async () => {
    try {
      const response = await apiClient.get('/compliance/analysis');
      setAnalyses(response.data);
    } catch (error) {
      console.error('加载分析历史失败:', error);
    }
  };

  const handleAnalyze = async () => {
    if (!selectedDocument && !documentContent.trim()) {
      alert('请选择文档或输入文档内容');
      return;
    }

    setAnalyzing(true);
    try {
      const requestData: any = {
        analysis_type: analysisType,
      };
      if (selectedDocument) {
        requestData.document_id = selectedDocument;
      } else {
        requestData.document_content = documentContent;
      }
      if (industryType) {
        requestData.industry_type = industryType;
      }

      const response = await apiClient.post('/compliance/analyze', requestData);
      setCurrentAnalysis(response.data);
      setResultDialogOpen(true);
      loadAnalysisHistory();
    } catch (error: any) {
      console.error('分析失败:', error);
      alert(error.response?.data?.detail || '分析失败，请重试');
    } finally {
      setAnalyzing(false);
    }
  };

  const handleBatchAnalyze = async () => {
    if (!selectedDocument) {
      alert('请选择要分析的文档');
      return;
    }

    setAnalyzing(true);
    try {
      const response = await apiClient.post('/compliance/analyze/batch', {
        document_ids: [selectedDocument],
        analysis_type: analysisType,
        industry_type: industryType,
      });
      alert(`批量分析已启动，批次ID: ${response.data.batch_id}`);
      loadAnalysisHistory();
    } catch (error: any) {
      console.error('批量分析失败:', error);
      alert(error.response?.data?.detail || '批量分析失败');
    } finally {
      setAnalyzing(false);
    }
  };

  const handleDownloadReport = async (analysisId: string) => {
    try {
      const response = await apiClient.get(`/compliance/reports/${analysisId}/download`, {
        responseType: 'blob',
      });
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `compliance_report_${analysisId}.pdf`);
      document.body.appendChild(link);
      link.click();
      link.remove();
    } catch (error) {
      console.error('下载报告失败:', error);
      alert('下载报告失败');
    }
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

  const getComplianceStatusColor = (status: string) => {
    switch (status) {
      case 'COMPLIANT': return 'success';
      case 'NON_COMPLIANT': return 'error';
      case 'PARTIAL': return 'warning';
      default: return 'default';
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
          合规分析
        </Typography>
        <Typography variant="subtitle1" color="text.secondary">
          对文档进行数据合规性分析，识别风险并生成合规报告
        </Typography>
      </Box>

      <Grid container spacing={3}>
        {/* 左侧：分析配置 */}
        <Grid item xs={12} md={4}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                分析配置
              </Typography>
              <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2, mt: 2 }}>
                <FormControl fullWidth>
                  <InputLabel>选择文档</InputLabel>
                  <Select
                    value={selectedDocument}
                    label="选择文档"
                    onChange={(e) => setSelectedDocument(e.target.value)}
                  >
                    <MenuItem value="">手动输入内容</MenuItem>
                    {documents.map((doc) => (
                      <MenuItem key={doc.id} value={doc.id}>
                        {doc.name}
                      </MenuItem>
                    ))}
                  </Select>
                </FormControl>

                {!selectedDocument && (
                  <TextField
                    label="文档内容"
                    multiline
                    rows={8}
                    fullWidth
                    value={documentContent}
                    onChange={(e) => setDocumentContent(e.target.value)}
                    placeholder="请输入要分析的文档内容..."
                  />
                )}

                <FormControl fullWidth>
                  <InputLabel>分析类型</InputLabel>
                  <Select
                    value={analysisType}
                    label="分析类型"
                    onChange={(e) => setAnalysisType(e.target.value)}
                  >
                    <MenuItem value="FULL">完整分析</MenuItem>
                    <MenuItem value="QUICK">快速分析</MenuItem>
                    <MenuItem value="DEEP">深度分析</MenuItem>
                  </Select>
                </FormControl>

                <FormControl fullWidth>
                  <InputLabel>行业类型</InputLabel>
                  <Select
                    value={industryType}
                    label="行业类型"
                    onChange={(e) => setIndustryType(e.target.value)}
                  >
                    <MenuItem value="">通用</MenuItem>
                    <MenuItem value="LAW_FIRM">律师事务所</MenuItem>
                    <MenuItem value="FINANCE">金融</MenuItem>
                    <MenuItem value="HEALTHCARE">医疗</MenuItem>
                    <MenuItem value="EDUCATION">教育</MenuItem>
                  </Select>
                </FormControl>

                <Button
                  variant="contained"
                  fullWidth
                  startIcon={<PlayIcon />}
                  onClick={handleAnalyze}
                  disabled={analyzing}
                  sx={{
                    background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
                    mt: 2,
                  }}
                >
                  {analyzing ? '分析中...' : '开始分析'}
                </Button>

                {selectedDocument && (
                  <Button
                    variant="outlined"
                    fullWidth
                    onClick={handleBatchAnalyze}
                    disabled={analyzing}
                  >
                    批量分析
                  </Button>
                )}
              </Box>

              {analyzing && (
                <Box sx={{ mt: 2 }}>
                  <LinearProgress />
                  <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
                    正在分析文档，请稍候...
                  </Typography>
                </Box>
              )}
            </CardContent>
          </Card>
        </Grid>

        {/* 右侧：分析历史 */}
        <Grid item xs={12} md={8}>
          <Card>
            <CardContent>
              <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
                <Typography variant="h6">分析历史</Typography>
                <Button
                  size="small"
                  startIcon={<HistoryIcon />}
                  onClick={loadAnalysisHistory}
                >
                  刷新
                </Button>
              </Box>

              {analyses.length === 0 ? (
                <Alert severity="info">暂无分析记录</Alert>
              ) : (
                <List>
                  {analyses.map((analysis) => (
                    <Paper key={analysis.analysis_id} sx={{ mb: 2, p: 2 }}>
                      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'start', mb: 1 }}>
                        <Box>
                          <Typography variant="subtitle1" sx={{ fontWeight: 600 }}>
                            分析 #{analysis.analysis_id.slice(0, 8)}
                          </Typography>
                          <Typography variant="caption" color="text.secondary">
                            {new Date(analysis.created_at).toLocaleString()}
                          </Typography>
                        </Box>
                        <Box sx={{ display: 'flex', gap: 1 }}>
                          <Chip
                            label={analysis.risk_level}
                            color={getRiskLevelColor(analysis.risk_level) as any}
                            size="small"
                          />
                          <Chip
                            label={analysis.compliance_status}
                            color={getComplianceStatusColor(analysis.compliance_status) as any}
                            size="small"
                          />
                          <Button
                            size="small"
                            startIcon={<DownloadIcon />}
                            onClick={() => handleDownloadReport(analysis.analysis_id)}
                          >
                            报告
                          </Button>
                        </Box>
                      </Box>
                      <Typography variant="body2" sx={{ mb: 1 }}>
                        风险评分: {analysis.risk_score}/100
                      </Typography>
                      <Typography variant="body2" color="text.secondary">
                        {analysis.analysis_summary}
                      </Typography>
                    </Paper>
                  ))}
                </List>
              )}
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* 分析结果对话框 */}
      <Dialog
        open={resultDialogOpen}
        onClose={() => setResultDialogOpen(false)}
        maxWidth="lg"
        fullWidth
      >
        <DialogTitle>分析结果</DialogTitle>
        <DialogContent>
          {currentAnalysis && (
            <Box sx={{ mt: 2 }}>
              {/* 风险评分 */}
              <Card sx={{ mb: 3, bgcolor: 'grey.50' }}>
                <CardContent>
                  <Grid container spacing={2}>
                    <Grid item xs={12} md={4}>
                      <Typography variant="subtitle2" color="text.secondary">
                        风险评分
                      </Typography>
                      <Typography variant="h4" sx={{ fontWeight: 'bold' }}>
                        {currentAnalysis.risk_score}/100
                      </Typography>
                    </Grid>
                    <Grid item xs={12} md={4}>
                      <Typography variant="subtitle2" color="text.secondary">
                        风险等级
                      </Typography>
                      <Chip
                        label={currentAnalysis.risk_level}
                        color={getRiskLevelColor(currentAnalysis.risk_level) as any}
                        sx={{ mt: 1 }}
                      />
                    </Grid>
                    <Grid item xs={12} md={4}>
                      <Typography variant="subtitle2" color="text.secondary">
                        合规状态
                      </Typography>
                      <Chip
                        label={currentAnalysis.compliance_status}
                        color={getComplianceStatusColor(currentAnalysis.compliance_status) as any}
                        sx={{ mt: 1 }}
                      />
                    </Grid>
                  </Grid>
                </CardContent>
              </Card>

              <Tabs value={tabValue} onChange={(_, v) => setTabValue(v)}>
                <Tab label="违规项" />
                <Tab label="敏感数据" />
                <Tab label="建议" />
                <Tab label="摘要" />
              </Tabs>

              {/* 违规项 */}
              {tabValue === 0 && (
                <Box sx={{ mt: 2 }}>
                  {currentAnalysis.violations.length === 0 ? (
                    <Alert severity="success">未发现违规项</Alert>
                  ) : (
                    <TableContainer>
                      <Table>
                        <TableHead>
                          <TableRow>
                            <TableCell>规则名称</TableCell>
                            <TableCell>严重程度</TableCell>
                            <TableCell>描述</TableCell>
                            <TableCell>位置</TableCell>
                          </TableRow>
                        </TableHead>
                        <TableBody>
                          {currentAnalysis.violations.map((violation, index) => (
                            <TableRow key={index}>
                              <TableCell>{violation.rule_name}</TableCell>
                              <TableCell>
                                <Chip
                                  label={violation.severity}
                                  color={getRiskLevelColor(violation.severity) as any}
                                  size="small"
                                />
                              </TableCell>
                              <TableCell>{violation.description}</TableCell>
                              <TableCell>{violation.location || '-'}</TableCell>
                            </TableRow>
                          ))}
                        </TableBody>
                      </Table>
                    </TableContainer>
                  )}
                </Box>
              )}

              {/* 敏感数据 */}
              {tabValue === 1 && (
                <Box sx={{ mt: 2 }}>
                  {currentAnalysis.sensitive_data.length === 0 ? (
                    <Alert severity="info">未发现敏感数据</Alert>
                  ) : (
                    <List>
                      {currentAnalysis.sensitive_data.map((data, index) => (
                        <Accordion key={index}>
                          <AccordionSummary expandIcon={<ExpandMoreIcon />}>
                            <Typography>
                              {data.type}: {data.value}
                            </Typography>
                          </AccordionSummary>
                          <AccordionDetails>
                            <Typography variant="body2" color="text.secondary">
                              位置: {data.location || '未知'}
                            </Typography>
                          </AccordionDetails>
                        </Accordion>
                      ))}
                    </List>
                  )}
                </Box>
              )}

              {/* 建议 */}
              {tabValue === 2 && (
                <Box sx={{ mt: 2 }}>
                  {currentAnalysis.recommendations.length === 0 ? (
                    <Alert severity="info">暂无建议</Alert>
                  ) : (
                    <List>
                      {currentAnalysis.recommendations.map((rec, index) => (
                        <ListItem key={index}>
                          <ListItemText
                            primary={rec}
                            primaryTypographyProps={{ variant: 'body1' }}
                          />
                        </ListItem>
                      ))}
                    </List>
                  )}
                </Box>
              )}

              {/* 摘要 */}
              {tabValue === 3 && (
                <Box sx={{ mt: 2 }}>
                  <Typography variant="body1" sx={{ whiteSpace: 'pre-wrap' }}>
                    {currentAnalysis.analysis_summary}
                  </Typography>
                </Box>
              )}
            </Box>
          )}
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setResultDialogOpen(false)}>关闭</Button>
          {currentAnalysis && (
            <Button
              variant="contained"
              startIcon={<DownloadIcon />}
              onClick={() => handleDownloadReport(currentAnalysis.analysis_id)}
            >
              下载报告
            </Button>
          )}
        </DialogActions>
      </Dialog>
    </Box>
  );
};

export default ComplianceAnalysis;

