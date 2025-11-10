import React, { useState, useEffect, useRef } from 'react';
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
  Tabs,
  Tab,
  Divider,
} from '@mui/material';
import {
  AccountTree as GraphIcon,
  Search as SearchIcon,
  Build as BuildIcon,
  Download as DownloadIcon,
  Refresh as RefreshIcon,
  Route as RouteIcon,
  Visibility as ViewIcon,
} from '@mui/icons-material';
import ForceGraph2D from 'react-force-graph-2d';
import { apiClient } from '../../services/api';
import { getApiUrl } from '../../config/config';

interface GraphEntity {
  id: string;
  name: string;
  type: string;
  properties?: Record<string, any>;
}

interface GraphRelation {
  id: string;
  source: string;
  target: string;
  type: string;
  properties?: Record<string, any>;
}

interface KnowledgeGraph {
  graph_id: string;
  entities: GraphEntity[];
  relations: GraphRelation[];
  metadata?: Record<string, any>;
}

const KnowledgeGraph: React.FC = () => {
  const [graphs, setGraphs] = useState<KnowledgeGraph[]>([]);
  const [loading, setLoading] = useState(false);
  const [buildDialogOpen, setBuildDialogOpen] = useState(false);
  const [queryDialogOpen, setQueryDialogOpen] = useState(false);
  const [selectedGraph, setSelectedGraph] = useState<KnowledgeGraph | null>(null);
  const [documentId, setDocumentId] = useState('');
  const [documentText, setDocumentText] = useState('');
  const [query, setQuery] = useState('');
  const [queryResults, setQueryResults] = useState<any[]>([]);
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [graphData, setGraphData] = useState<any>(null);
  const [visualizationTab, setVisualizationTab] = useState(0);
  const [pathDialogOpen, setPathDialogOpen] = useState(false);
  const [pathSourceId, setPathSourceId] = useState('');
  const [pathTargetId, setPathTargetId] = useState('');
  const [pathResults, setPathResults] = useState<any[]>([]);
  const [pathLoading, setPathLoading] = useState(false);
  const [exporting, setExporting] = useState(false);

  useEffect(() => {
    // 这里可以加载已构建的图谱列表
  }, []);

  const handleBuildGraph = async () => {
    if (!documentId && !documentText.trim()) {
      alert('请提供文档ID或文档内容');
      return;
    }

    setLoading(true);
    try {
      const requestData: any = {};
      if (documentId && documentId.trim()) {
        requestData.document_id = documentId;
      }
      if (documentText.trim()) {
        requestData.document_text = documentText;
      }

      // 如果没有document_text，至少需要一个
      if (!requestData.document_text && !requestData.document_id) {
        alert('请提供文档ID或文档内容');
        return;
      }

      const response = await apiClient.post('/knowledge-graph/build', requestData);
      setSelectedGraph(response.data);
      
      // 构建图形化数据
      const graphDataForViz = {
        nodes: response.data.entities.map((e: any) => ({
          id: e.id,
          name: e.name,
          type: e.type,
          ...(e.properties || {})
        })),
        links: response.data.relations.map((r: any) => ({
          source: r.source_id || r.source,
          target: r.target_id || r.target,
          type: r.relation_type || r.type,
          ...(r.properties || {})
        }))
      };
      setGraphData(graphDataForViz);
      
      setBuildDialogOpen(false);
      setDocumentText('');
      setDocumentId('');
    } catch (error: any) {
      console.error('构建图谱失败:', error);
      alert(error.response?.data?.detail || '构建图谱失败');
    } finally {
      setLoading(false);
    }
  };

  const handleQuery = async () => {
    if (!query.trim()) {
      alert('请输入查询关键词');
      return;
    }

    setLoading(true);
    try {
      const response = await apiClient.get('/knowledge-graph/query', {
        params: { query, limit: 10 },
      });
      setQueryResults(response.data);
      setQueryDialogOpen(true);
    } catch (error: any) {
      console.error('查询失败:', error);
      alert(error.response?.data?.detail || '查询失败');
    } finally {
      setLoading(false);
    }
  };

  const handleQueryEntity = async (entityId: string) => {
    setLoading(true);
    try {
      const response = await apiClient.get(`/knowledge-graph/entities/${entityId}/relations`);
      setQueryResults([response.data]);
      setQueryDialogOpen(true);
    } catch (error: any) {
      console.error('查询实体失败:', error);
      alert('查询实体失败');
    } finally {
      setLoading(false);
    }
  };

  const handleFindPath = async () => {
    if (!pathSourceId.trim() || !pathTargetId.trim()) {
      alert('请输入源实体ID和目标实体ID');
      return;
    }

    setPathLoading(true);
    try {
      const response = await apiClient.get('/knowledge-graph/path', {
        params: {
          source_id: pathSourceId,
          target_id: pathTargetId,
        },
      });
      setPathResults(response.data.paths || []);
      setPathDialogOpen(true);
    } catch (error: any) {
      console.error('查找路径失败:', error);
      alert(error.response?.data?.detail || '查找路径失败');
    } finally {
      setPathLoading(false);
    }
  };

  const handleExportGraph = async (format: 'json' | 'graphml') => {
    if (!selectedGraph) {
      alert('请先构建图谱');
      return;
    }

    setExporting(true);
    try {
      const response = await fetch(
        `/api/v1/knowledge-graph/export?format=${format}`,
        {
          method: 'GET',
          headers: {
            'Authorization': `Bearer ${localStorage.getItem('auth_token')}`,
          },
        }
      );

      if (!response.ok) {
        throw new Error('导出失败');
      }

      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `knowledge-graph.${format === 'json' ? 'json' : 'graphml'}`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
    } catch (error: any) {
      console.error('导出失败:', error);
      alert('导出失败');
    } finally {
      setExporting(false);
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
          知识图谱
        </Typography>
        <Typography variant="subtitle1" color="text.secondary">
          构建和查询法律知识图谱，可视化实体和关系
        </Typography>
      </Box>

      <Grid container spacing={3}>
        {/* 左侧：操作面板 */}
        <Grid item xs={12} md={4}>
          <Card sx={{ mb: 3 }}>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                构建图谱
              </Typography>
              <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2, mt: 2 }}>
                <TextField
                  label="文档ID（可选）"
                  fullWidth
                  value={documentId}
                  onChange={(e) => setDocumentId(e.target.value)}
                  placeholder="输入文档ID"
                />
                <TextField
                  label="文档内容"
                  multiline
                  rows={6}
                  fullWidth
                  value={documentText}
                  onChange={(e) => setDocumentText(e.target.value)}
                  placeholder="或直接输入文档内容..."
                />
                <Button
                  variant="contained"
                  fullWidth
                  startIcon={<BuildIcon />}
                  onClick={handleBuildGraph}
                  disabled={loading}
                  sx={{
                    background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
                  }}
                >
                  {loading ? '构建中...' : '构建图谱'}
                </Button>
              </Box>
            </CardContent>
          </Card>

          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                图谱查询
              </Typography>
              <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2, mt: 2 }}>
                <TextField
                  label="查询关键词"
                  fullWidth
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                  placeholder="输入查询关键词..."
                />
                <Button
                  variant="outlined"
                  fullWidth
                  startIcon={<SearchIcon />}
                  onClick={handleQuery}
                  disabled={loading}
                >
                  查询
                </Button>
              </Box>
            </CardContent>
          </Card>

          <Card sx={{ mt: 3 }}>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                路径查询
              </Typography>
              <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2, mt: 2 }}>
                <TextField
                  label="源实体ID"
                  fullWidth
                  size="small"
                  value={pathSourceId}
                  onChange={(e) => setPathSourceId(e.target.value)}
                  placeholder="输入源实体ID..."
                />
                <TextField
                  label="目标实体ID"
                  fullWidth
                  size="small"
                  value={pathTargetId}
                  onChange={(e) => setPathTargetId(e.target.value)}
                  placeholder="输入目标实体ID..."
                />
                <Button
                  variant="outlined"
                  fullWidth
                  startIcon={<RouteIcon />}
                  onClick={handleFindPath}
                  disabled={pathLoading || !pathSourceId.trim() || !pathTargetId.trim()}
                >
                  {pathLoading ? '查询中...' : '查找路径'}
                </Button>
              </Box>
            </CardContent>
          </Card>

          <Card sx={{ mt: 3 }}>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                导出图谱
              </Typography>
              <Box sx={{ display: 'flex', flexDirection: 'column', gap: 1, mt: 2 }}>
                <Button
                  variant="outlined"
                  fullWidth
                  startIcon={<DownloadIcon />}
                  onClick={() => handleExportGraph('json')}
                  disabled={exporting || !selectedGraph}
                >
                  {exporting ? '导出中...' : '导出JSON'}
                </Button>
                <Button
                  variant="outlined"
                  fullWidth
                  startIcon={<DownloadIcon />}
                  onClick={() => handleExportGraph('graphml')}
                  disabled={exporting || !selectedGraph}
                >
                  {exporting ? '导出中...' : '导出GraphML'}
                </Button>
              </Box>
            </CardContent>
          </Card>
        </Grid>

        {/* 右侧：图谱可视化 */}
        <Grid item xs={12} md={8}>
          <Card>
            <CardContent>
              <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
                <Typography variant="h6">图谱可视化</Typography>
                <Box sx={{ display: 'flex', gap: 1 }}>
                  {selectedGraph && (
                    <Button
                      size="small"
                      startIcon={<DownloadIcon />}
                      onClick={() => handleExportGraph('json')}
                      disabled={exporting}
                    >
                      导出
                    </Button>
                  )}
                  <Button
                    size="small"
                    startIcon={<RefreshIcon />}
                    onClick={() => {
                      if (selectedGraph) {
                        // 重新构建图形数据
                        const graphDataForViz = {
                          nodes: selectedGraph.entities.map((e: any) => ({
                            id: e.id,
                            name: e.name,
                            type: e.type,
                            ...e.properties
                          })),
                          links: selectedGraph.relations.map((r: any) => ({
                            source: r.source_id || r.source,
                            target: r.target_id || r.target,
                            type: r.relation_type || r.type,
                            ...r.properties
                          }))
                        };
                        setGraphData(graphDataForViz);
                      }
                    }}
                  >
                    刷新
                  </Button>
                </Box>
              </Box>

              {selectedGraph ? (
                <Box>
                  <Tabs value={visualizationTab} onChange={(_, v) => setVisualizationTab(v)} sx={{ mb: 2 }}>
                    <Tab label="图形视图" />
                    <Tab label="列表视图" />
                  </Tabs>

                  {visualizationTab === 0 && graphData ? (
                    <Paper sx={{ height: 600, position: 'relative', bgcolor: 'grey.50' }}>
                      <ForceGraph2D
                        graphData={graphData}
                        nodeLabel={(node: any) => `${node.name} (${node.type})`}
                        nodeColor={(node: any) => {
                          const colors: Record<string, string> = {
                            '法规名称': '#667eea',
                            '条款编号': '#764ba2',
                            '责任主体': '#f093fb',
                            '义务项': '#4facfe',
                            '风险点': '#f093fb',
                          };
                          return colors[node.type] || '#999';
                        }}
                        linkLabel={(link: any) => link.type}
                        linkColor={() => '#999'}
                        linkWidth={2}
                        nodeCanvasObject={(node: any, ctx: CanvasRenderingContext2D) => {
                          const label = node.name;
                          const fontSize = 12;
                          ctx.font = `${fontSize}px Sans-Serif`;
                          ctx.textAlign = 'center';
                          ctx.textBaseline = 'middle';
                          ctx.fillStyle = '#333';
                          ctx.fillText(label, node.x || 0, (node.y || 0) + 4);
                        }}
                        onNodeClick={(node: any) => {
                          handleQueryEntity(node.id);
                        }}
                      />
                    </Paper>
                  ) : (
                    <Paper sx={{ p: 3, minHeight: 400, bgcolor: 'grey.50' }}>
                      <Typography variant="subtitle1" gutterBottom>
                        实体 ({selectedGraph.entities.length})
                      </Typography>
                      <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 1, mb: 3 }}>
                        {selectedGraph.entities.map((entity: any) => (
                          <Chip
                            key={entity.id}
                            label={`${entity.name} (${entity.type})`}
                            onClick={() => handleQueryEntity(entity.id)}
                            sx={{ cursor: 'pointer' }}
                          />
                        ))}
                      </Box>

                      <Typography variant="subtitle1" gutterBottom>
                        关系 ({selectedGraph.relations.length})
                      </Typography>
                      <List>
                        {selectedGraph.relations.map((relation: any) => (
                          <ListItem key={relation.id}>
                            <ListItemText
                              primary={
                                <Typography variant="body2">
                                  <strong>{relation.source || 'Unknown'}</strong> -{' '}
                                  <Chip label={relation.relation_type || relation.type} size="small" /> -{' '}
                                  <strong>{relation.target || 'Unknown'}</strong>
                                </Typography>
                              }
                            />
                          </ListItem>
                        ))}
                      </List>
                    </Paper>
                  )}
                </Box>
              ) : (
                <Alert severity="info">
                  请先构建知识图谱，或从文档中提取实体和关系
                </Alert>
              )}
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* 查询结果对话框 */}
      <Dialog
        open={queryDialogOpen}
        onClose={() => setQueryDialogOpen(false)}
        maxWidth="md"
        fullWidth
      >
        <DialogTitle>查询结果</DialogTitle>
        <DialogContent>
          {queryResults.length === 0 ? (
            <Alert severity="info">未找到相关结果</Alert>
          ) : (
            <List>
              {queryResults.map((result, index) => (
                <Paper key={index} sx={{ p: 2, mb: 2 }}>
                  <Typography variant="body1" sx={{ fontWeight: 600 }}>
                    {result.entity?.name || result.name || result.entity_type || '结果'}
                  </Typography>
                  <Typography variant="body2" color="text.secondary">
                    {JSON.stringify(result, null, 2)}
                  </Typography>
                </Paper>
              ))}
            </List>
          )}
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setQueryDialogOpen(false)}>关闭</Button>
        </DialogActions>
      </Dialog>

      {/* 路径查询结果对话框 */}
      <Dialog
        open={pathDialogOpen}
        onClose={() => setPathDialogOpen(false)}
        maxWidth="lg"
        fullWidth
      >
        <DialogTitle>路径查询结果</DialogTitle>
        <DialogContent>
          {pathLoading ? (
            <Box sx={{ display: 'flex', justifyContent: 'center', p: 4 }}>
              <CircularProgress />
            </Box>
          ) : pathResults.length === 0 ? (
            <Alert severity="info">未找到路径</Alert>
          ) : (
            <Box sx={{ mt: 2 }}>
              <Typography variant="body2" color="text.secondary" gutterBottom>
                找到 {pathResults.length} 条路径
              </Typography>
              <Divider sx={{ my: 2 }} />
              {pathResults.map((path, index) => (
                <Paper key={index} sx={{ p: 2, mb: 2 }}>
                  <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 2 }}>
                    <Chip label={`路径 ${index + 1}`} color="primary" size="small" />
                    <Typography variant="caption" color="text.secondary">
                      路径长度: {path.length} 步
                    </Typography>
                  </Box>
                  <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 1, alignItems: 'center', mb: 2 }}>
                    {path.path?.map((entityId: string, idx: number) => {
                      const entity = selectedGraph?.entities.find((e: any) => e.id === entityId);
                      return (
                        <React.Fragment key={idx}>
                          <Chip
                            label={entity?.name || entityId}
                            size="small"
                            color="primary"
                            variant="outlined"
                          />
                          {idx < (path.path?.length || 0) - 1 && (
                            <Typography variant="body2" color="text.secondary">
                              →
                            </Typography>
                          )}
                        </React.Fragment>
                      );
                    })}
                  </Box>
                  {path.relations && path.relations.length > 0 && (
                    <Box>
                      <Typography variant="subtitle2" gutterBottom>
                        关系详情:
                      </Typography>
                      <List dense>
                        {path.relations.map((rel: any, relIdx: number) => (
                          <ListItem key={relIdx}>
                            <ListItemText
                              primary={
                                <Typography variant="body2">
                                  <strong>{rel.source?.name}</strong> -{' '}
                                  <Chip label={rel.relation_type} size="small" /> -{' '}
                                  <strong>{rel.target?.name}</strong>
                                </Typography>
                              }
                            />
                          </ListItem>
                        ))}
                      </List>
                    </Box>
                  )}
                </Paper>
              ))}
            </Box>
          )}
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setPathDialogOpen(false)}>关闭</Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
};

export default KnowledgeGraph;

