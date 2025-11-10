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
  Tabs,
  Tab,
  Accordion,
  AccordionSummary,
  AccordionDetails,
} from '@mui/material';
import {
  Gavel as LegalIcon,
  PlayArrow as PlayIcon,
  ExpandMore as ExpandMoreIcon,
  Person as PersonIcon,
  Description as DocumentIcon,
  Link as LinkIcon,
  Fingerprint as FingerprintIcon,
} from '@mui/icons-material';
import { apiClient } from '../../services/api';

interface KnowledgeSource {
  rank: number;
  content: string;
  similarity_score: number;
  document_id: string;
  document_name: string;
  document_type?: string;
  page_number?: string;
  chunk_index?: string;
}

interface LegalEntity {
  type: string;
  name: string;
  confidence: number;
  context?: string;
  knowledge_sources?: KnowledgeSource[];
  trace_id?: string;
}

interface LegalObligation {
  type: string;
  content: string;
  source: string;
  confidence: number;
  knowledge_sources?: KnowledgeSource[];
  trace_id?: string;
}

const LegalService: React.FC = () => {
  const [text, setText] = useState('');
  const [processing, setProcessing] = useState(false);
  const [tabValue, setTabValue] = useState(0);
  const [entities, setEntities] = useState<LegalEntity[]>([]);
  const [obligations, setObligations] = useState<LegalObligation[]>([]);
  const [relations, setRelations] = useState<any[]>([]);
  const [assessment, setAssessment] = useState<any>(null);
  const [traceId, setTraceId] = useState<string | null>(null);

  // 知识库来源展示组件
  const KnowledgeSourcesDisplay: React.FC<{ sources?: KnowledgeSource[] }> = ({ sources }) => {
    if (!sources || sources.length === 0) {
      return null;
    }

    return (
      <Box sx={{ mt: 2, pt: 2, borderTop: '1px solid #e0e0e0' }}>
        <Typography variant="subtitle2" sx={{ mb: 1, display: 'flex', alignItems: 'center', gap: 0.5 }}>
          <LinkIcon fontSize="small" />
          知识库来源
        </Typography>
        <List dense>
          {sources.map((source, idx) => (
            <ListItem key={idx} sx={{ px: 0 }}>
              <ListItemText
                primary={
                  <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                    <Chip label={`#${source.rank}`} size="small" color="primary" />
                    <Typography variant="body2" sx={{ fontWeight: 500 }}>
                      {source.document_name || '未知文档'}
                    </Typography>
                    <Chip 
                      label={`相似度: ${(source.similarity_score * 100).toFixed(1)}%`} 
                      size="small" 
                      color={source.similarity_score > 0.7 ? 'success' : 'default'}
                    />
                  </Box>
                }
                secondary={
                  <Box sx={{ mt: 0.5 }}>
                    <Typography variant="caption" color="text.secondary" sx={{ display: 'block' }}>
                      {source.content}
                    </Typography>
                    {source.document_id && (
                      <Typography variant="caption" color="text.secondary" sx={{ display: 'block', mt: 0.5 }}>
                        文档ID: {source.document_id}
                        {source.page_number && ` | 页码: ${source.page_number}`}
                      </Typography>
                    )}
                  </Box>
                }
              />
            </ListItem>
          ))}
        </List>
      </Box>
    );
  };

  // 追溯ID展示组件
  const TraceIdDisplay: React.FC<{ traceId?: string | null }> = ({ traceId }) => {
    if (!traceId) {
      return null;
    }

    return (
      <Box sx={{ mt: 2, pt: 2, borderTop: '1px solid #e0e0e0' }}>
        <Typography variant="subtitle2" sx={{ mb: 1, display: 'flex', alignItems: 'center', gap: 0.5 }}>
          <FingerprintIcon fontSize="small" />
          追溯ID
        </Typography>
        <Box sx={{ 
          p: 1, 
          bgcolor: '#f5f5f5', 
          borderRadius: 1,
          fontFamily: 'monospace',
          fontSize: '0.75rem',
          wordBreak: 'break-all'
        }}>
          {traceId}
        </Box>
        <Typography variant="caption" color="text.secondary" sx={{ mt: 0.5, display: 'block' }}>
          使用此ID可追溯本次分析的全过程，包括知识库检索、LLM推理等步骤
        </Typography>
      </Box>
    );
  };

  const handleExtractEntities = async () => {
    if (!text.trim()) {
      alert('请输入文本内容');
      return;
    }

    setProcessing(true);
    try {
      const response = await apiClient.post('/legal/entities', { text });
      setEntities(response.data.entities || []);
      setTraceId(response.data.trace_id || null);
      setTabValue(0);
    } catch (error: any) {
      console.error('提取实体失败:', error);
      alert(error.response?.data?.detail || '提取实体失败');
    } finally {
      setProcessing(false);
    }
  };

  const handleIdentifyObligations = async () => {
    if (!text.trim()) {
      alert('请输入文本内容');
      return;
    }

    setProcessing(true);
    try {
      const response = await apiClient.post('/legal/obligations', { text });
      setObligations(response.data.obligations || []);
      setTraceId(response.data.trace_id || null);
      setTabValue(1);
    } catch (error: any) {
      console.error('识别义务失败:', error);
      alert(error.response?.data?.detail || '识别义务失败');
    } finally {
      setProcessing(false);
    }
  };

  const handleRelateProvisions = async () => {
    if (!text.trim()) {
      alert('请输入文本内容');
      return;
    }

    setProcessing(true);
    try {
      const response = await apiClient.post('/legal/relations', { text });
      setRelations(response.data.relations || []);
      setTraceId(response.data.trace_id || null);
      setTabValue(2);
    } catch (error: any) {
      console.error('关联条款失败:', error);
      alert(error.response?.data?.detail || '关联条款失败');
    } finally {
      setProcessing(false);
    }
  };

  const handleAssess = async () => {
    if (!text.trim()) {
      alert('请输入文本内容');
      return;
    }

    setProcessing(true);
    try {
      const response = await apiClient.post('/legal/assess', { text });
      setAssessment(response.data);
      setTraceId(response.data.trace_id || null);
      setTabValue(3);
    } catch (error: any) {
      console.error('合规评估失败:', error);
      alert(error.response?.data?.detail || '合规评估失败');
    } finally {
      setProcessing(false);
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
          法律应用服务
        </Typography>
        <Typography variant="subtitle1" color="text.secondary">
          提取法律实体、识别法律义务、进行合规评估
        </Typography>
      </Box>

      <Grid container spacing={3}>
        {/* 左侧：输入 */}
        <Grid item xs={12} md={4}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                输入文本
              </Typography>
              <TextField
                label="法律文档内容"
                multiline
                rows={12}
                fullWidth
                value={text}
                onChange={(e) => setText(e.target.value)}
                placeholder="请输入法律文档内容..."
                sx={{ mt: 2 }}
              />
              <Box sx={{ display: 'flex', flexDirection: 'column', gap: 1, mt: 2 }}>
                <Button
                  variant="contained"
                  fullWidth
                  startIcon={<PlayIcon />}
                  onClick={handleExtractEntities}
                  disabled={processing}
                  sx={{
                    background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
                  }}
                >
                  提取实体
                </Button>
                <Button
                  variant="outlined"
                  fullWidth
                  startIcon={<PlayIcon />}
                  onClick={handleIdentifyObligations}
                  disabled={processing}
                >
                  识别义务
                </Button>
                <Button
                  variant="outlined"
                  fullWidth
                  startIcon={<PlayIcon />}
                  onClick={handleRelateProvisions}
                  disabled={processing}
                >
                  关联条款
                </Button>
                <Button
                  variant="outlined"
                  fullWidth
                  startIcon={<PlayIcon />}
                  onClick={handleAssess}
                  disabled={processing}
                >
                  合规评估
                </Button>
              </Box>
            </CardContent>
          </Card>
        </Grid>

        {/* 右侧：结果 */}
        <Grid item xs={12} md={8}>
          <Card>
            <CardContent>
              <Tabs value={tabValue} onChange={(_, v) => setTabValue(v)}>
                <Tab label="法律实体" />
                <Tab label="法律义务" />
                <Tab label="条款关联" />
                <Tab label="合规评估" />
              </Tabs>

              {processing && (
                <Box sx={{ display: 'flex', justifyContent: 'center', p: 4 }}>
                  <CircularProgress />
                </Box>
              )}

              {/* 法律实体 */}
              {!processing && tabValue === 0 && (
                <Box sx={{ mt: 2 }}>
                  {entities.length === 0 ? (
                    <Alert severity="info">请先提取法律实体</Alert>
                  ) : (
                    <List>
                      {entities.map((entity, index) => (
                        <Paper key={index} sx={{ p: 2, mb: 1 }}>
                          <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'start' }}>
                            <Box>
                              <Typography variant="subtitle1" sx={{ fontWeight: 600 }}>
                                {entity.name}
                              </Typography>
                              <Chip label={entity.type} size="small" sx={{ mt: 0.5 }} />
                            </Box>
                            <Chip
                              label={`${(entity.confidence * 100).toFixed(0)}%`}
                              color={entity.confidence > 0.8 ? 'success' : 'default'}
                              size="small"
                            />
                          </Box>
                          {entity.context && (
                            <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
                              上下文: {entity.context}
                            </Typography>
                          )}
                          <KnowledgeSourcesDisplay sources={entity.knowledge_sources} />
                        </Paper>
                      ))}
                    </List>
                  )}
                  <TraceIdDisplay traceId={traceId} />
                </Box>
              )}

              {/* 法律义务 */}
              {!processing && tabValue === 1 && (
                <Box sx={{ mt: 2 }}>
                  {obligations.length === 0 ? (
                    <Alert severity="info">请先识别法律义务</Alert>
                  ) : (
                    <List>
                      {obligations.map((obligation, index) => (
                        <Accordion key={index}>
                          <AccordionSummary expandIcon={<ExpandMoreIcon />}>
                            <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                              <Chip label={obligation.type} size="small" />
                              <Typography variant="body2" sx={{ flex: 1 }}>
                                {obligation.content.substring(0, 100)}...
                              </Typography>
                            </Box>
                          </AccordionSummary>
                          <AccordionDetails>
                            <Typography variant="body2" sx={{ mb: 1 }}>
                              {obligation.content}
                            </Typography>
                            <Typography variant="caption" color="text.secondary">
                              来源: {obligation.source} | 置信度:{' '}
                              {(obligation.confidence * 100).toFixed(0)}%
                            </Typography>
                            <KnowledgeSourcesDisplay sources={obligation.knowledge_sources} />
                          </AccordionDetails>
                        </Accordion>
                      ))}
                    </List>
                  )}
                  <TraceIdDisplay traceId={traceId} />
                </Box>
              )}

              {/* 条款关联 */}
              {!processing && tabValue === 2 && (
                <Box sx={{ mt: 2 }}>
                  {relations.length === 0 ? (
                    <Alert severity="info">请先关联条款</Alert>
                  ) : (
                    <List>
                      {relations.map((relation, index) => (
                        <Paper key={index} sx={{ p: 2, mb: 1 }}>
                          <Typography variant="body1">
                            <strong>{relation.source}</strong> →{' '}
                            <Chip label={relation.relation_type} size="small" /> →{' '}
                            <strong>{relation.target}</strong>
                          </Typography>
                          {relation.knowledge_sources && (
                            <KnowledgeSourcesDisplay sources={relation.knowledge_sources} />
                          )}
                        </Paper>
                      ))}
                    </List>
                  )}
                  <TraceIdDisplay traceId={traceId} />
                </Box>
              )}

              {/* 合规评估 */}
              {!processing && tabValue === 3 && (
                <Box sx={{ mt: 2 }}>
                  {!assessment ? (
                    <Alert severity="info">请先进行合规评估</Alert>
                  ) : (
                    <Paper sx={{ p: 3 }}>
                      <Typography variant="h6" gutterBottom>
                        评估结果
                      </Typography>
                      <Typography variant="body1" sx={{ mb: 2 }}>
                        {assessment.assessment_result || JSON.stringify(assessment, null, 2)}
                      </Typography>
                      <KnowledgeSourcesDisplay sources={assessment.knowledge_sources} />
                      <TraceIdDisplay traceId={traceId} />
                    </Paper>
                  )}
                </Box>
              )}
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Box>
  );
};

export default LegalService;

