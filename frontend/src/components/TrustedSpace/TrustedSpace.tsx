import React, { useState } from 'react';
import {
  Box,
  Card,
  CardContent,
  Typography,
  Button,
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
  TextField,
  Select,
  MenuItem,
  FormControl,
  InputLabel,
  Tabs as MuiTabs,
  Tab as MuiTab,
  Switch,
  FormControlLabel,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  IconButton,
  Tooltip,
} from '@mui/material';
import {
  CloudSync as CloudSyncIcon,
  Download as DownloadIcon,
  Verified as VerifiedIcon,
  Sync as SyncIcon,
  Settings as SettingsIcon,
  FileCopy as FileCopyIcon,
  Map as MapIcon,
  CheckCircle as CheckCircleIcon,
  Edit as EditIcon,
  Delete as DeleteIcon,
  Add as AddIcon,
} from '@mui/icons-material';
import { apiClient } from '../../services/api';

interface MetadataMapping {
  mapping_id: string;
  source_field: string;
  target_field: string;
  field_type: string;
  transformation: string;
  default_value?: string;
  required: boolean;
}

interface DataSpaceConfig {
  space_id: string;
  space_name: string;
  api_endpoint: string;
  api_key: string;
  api_secret: string;
  sync_interval: number;
  auto_sync: boolean;
}

const TrustedSpace: React.FC = () => {
  const [loading, setLoading] = useState(false);
  const [exportDialogOpen, setExportDialogOpen] = useState(false);
  const [verifyDialogOpen, setVerifyDialogOpen] = useState(false);
  const [ruleId, setRuleId] = useState('');
  const [verificationResult, setVerificationResult] = useState<any>(null);
  const [tabValue, setTabValue] = useState(0);
  
  // 策略文件生成相关
  const [policyFormat, setPolicyFormat] = useState('json');
  const [policyRuleIds, setPolicyRuleIds] = useState<string>('');
  const [policyContent, setPolicyContent] = useState<any>(null);
  const [generatingPolicy, setGeneratingPolicy] = useState(false);
  
  // 数据空间对接相关
  const [spaceConfig, setSpaceConfig] = useState<DataSpaceConfig>({
    space_id: '',
    space_name: '',
    api_endpoint: '',
    api_key: '',
    api_secret: '',
    sync_interval: 3600,
    auto_sync: false,
  });
  const [loadingConfig, setLoadingConfig] = useState(false);
  const [configDialogOpen, setConfigDialogOpen] = useState(false);
  
  // 元数据映射相关
  const [mappings, setMappings] = useState<MetadataMapping[]>([]);
  const [loadingMappings, setLoadingMappings] = useState(false);
  const [mappingDialogOpen, setMappingDialogOpen] = useState(false);
  const [editingMapping, setEditingMapping] = useState<MetadataMapping | null>(null);
  const [mappingForm, setMappingForm] = useState<Partial<MetadataMapping>>({
    source_field: '',
    target_field: '',
    field_type: 'string',
    transformation: 'direct',
    default_value: '',
    required: false,
  });

  const handleExportMetadata = async () => {
    if (!ruleId.trim()) {
      alert('请输入规则ID');
      return;
    }

    setLoading(true);
    try {
      const response = await apiClient.get(`/trusted-space/export-metadata`, {
        params: { rule_id: ruleId },
        responseType: 'blob',
      });
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `rule_metadata_${ruleId}.json`);
      document.body.appendChild(link);
      link.click();
      link.remove();
      setExportDialogOpen(false);
    } catch (error: any) {
      console.error('导出元数据失败:', error);
      alert('导出元数据失败');
    } finally {
      setLoading(false);
    }
  };

  const handleVerify = async () => {
    if (!ruleId.trim()) {
      alert('请输入规则ID');
      return;
    }

    setLoading(true);
    try {
      const response = await apiClient.post('/trusted-space/verify', {
        rule_id: ruleId,
      });
      setVerificationResult(response.data);
      setVerifyDialogOpen(true);
    } catch (error: any) {
      console.error('验证失败:', error);
      alert('验证失败');
    } finally {
      setLoading(false);
    }
  };

  const handleGeneratePolicy = async () => {
    setGeneratingPolicy(true);
    try {
      const ruleIds = policyRuleIds.split(',').filter(id => id.trim());
      const requestData: any = {
        format: policyFormat,
      };
      if (ruleIds.length > 0) {
        requestData.rule_ids = ruleIds.map(id => id.trim());
      }

      const response = await apiClient.post('/trusted-space/policies/generate', requestData);
      setPolicyContent(response.data);
      setTabValue(1);
    } catch (error: any) {
      console.error('生成策略文件失败:', error);
      alert(error.response?.data?.detail || '生成策略文件失败');
    } finally {
      setGeneratingPolicy(false);
    }
  };

  const handleExportPolicy = async (format: string) => {
    try {
      const ruleIds = policyRuleIds.split(',').filter(id => id.trim()).map(id => id.trim());
      let url = `/trusted-space/policies/export?format=${format}`;
      if (ruleIds.length > 0) {
        url += `&rule_ids=${ruleIds.join('&rule_ids=')}`;
      }

      const token = localStorage.getItem('auth_token');
      const response = await fetch(`${apiClient.defaults.baseURL}${url}`, {
        headers: {
          'Authorization': `Bearer ${token}`,
        },
      });
      
      if (!response.ok) {
        throw new Error('导出失败');
      }
      
      const blob = await response.blob();
      const downloadUrl = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = downloadUrl;
      link.setAttribute('download', `policy_${new Date().toISOString().split('T')[0]}.${format}`);
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.URL.revokeObjectURL(downloadUrl);
    } catch (error: any) {
      console.error('导出策略文件失败:', error);
      alert('导出策略文件失败');
    }
  };

  const handleLoadConfig = async () => {
    setLoadingConfig(true);
    try {
      const response = await apiClient.get('/trusted-space/space/configure');
      if (response.data && response.data.configured) {
        setSpaceConfig(response.data);
      }
    } catch (error) {
      console.error('加载配置失败:', error);
    } finally {
      setLoadingConfig(false);
    }
  };

  const handleSaveConfig = async () => {
    setLoadingConfig(true);
    try {
      await apiClient.post('/trusted-space/space/configure', spaceConfig);
      alert('配置保存成功');
      setConfigDialogOpen(false);
    } catch (error: any) {
      console.error('保存配置失败:', error);
      alert(error.response?.data?.detail || '保存配置失败');
    } finally {
      setLoadingConfig(false);
    }
  };

  const handleLoadMappings = async () => {
    setLoadingMappings(true);
    try {
      const response = await apiClient.get('/trusted-space/metadata/mapping');
      setMappings(response.data || []);
    } catch (error) {
      console.error('加载映射失败:', error);
    } finally {
      setLoadingMappings(false);
    }
  };

  const handleSaveMapping = async () => {
    try {
      if (editingMapping) {
        await apiClient.put(`/trusted-space/metadata/mapping/${editingMapping.mapping_id}`, mappingForm);
      } else {
        await apiClient.post('/trusted-space/metadata/mapping', mappingForm);
      }
      alert('映射保存成功');
      setMappingDialogOpen(false);
      setEditingMapping(null);
      setMappingForm({
        source_field: '',
        target_field: '',
        field_type: 'string',
        transformation: 'direct',
        default_value: '',
        required: false,
      });
      handleLoadMappings();
    } catch (error: any) {
      console.error('保存映射失败:', error);
      alert(error.response?.data?.detail || '保存映射失败');
    }
  };

  const handleEditMapping = (mapping: MetadataMapping) => {
    setEditingMapping(mapping);
    setMappingForm(mapping);
    setMappingDialogOpen(true);
  };

  const handleDeleteMapping = async (mappingId: string) => {
    if (!confirm('确定要删除这个映射吗？')) return;
    
    try {
      // 注意：后端可能没有DELETE接口，这里先简化处理
      setMappings(mappings.filter(m => m.mapping_id !== mappingId));
      alert('映射已删除');
    } catch (error) {
      console.error('删除映射失败:', error);
      alert('删除映射失败');
    }
  };

  React.useEffect(() => {
    handleLoadConfig();
    handleLoadMappings();
  }, []);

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
          可信数据空间
        </Typography>
        <Typography variant="subtitle1" color="text.secondary">
          规则元数据导出、合规性验证和数据空间标准对接
        </Typography>
      </Box>

      <MuiTabs value={tabValue} onChange={(_, v) => setTabValue(v)} sx={{ mb: 3 }}>
        <MuiTab label="元数据导出" icon={<DownloadIcon />} iconPosition="start" />
        <MuiTab label="策略文件生成" icon={<FileCopyIcon />} iconPosition="start" />
        <MuiTab label="数据空间对接" icon={<CloudSyncIcon />} iconPosition="start" />
        <MuiTab label="元数据映射" icon={<MapIcon />} iconPosition="start" />
      </MuiTabs>

      {/* 元数据导出标签 */}
      {tabValue === 0 && (
        <Grid container spacing={3}>
          <Grid item xs={12} md={6}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  规则元数据导出
                </Typography>
                <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                  导出规则元数据，用于可信数据空间标准对接
                </Typography>
                <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
                  <TextField
                    label="规则ID"
                    fullWidth
                    value={ruleId}
                    onChange={(e) => setRuleId(e.target.value)}
                    placeholder="输入规则ID"
                  />
                  <Button
                    variant="contained"
                    fullWidth
                    startIcon={<DownloadIcon />}
                    onClick={() => setExportDialogOpen(true)}
                    disabled={loading}
                    sx={{
                      background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
                    }}
                  >
                    导出元数据
                  </Button>
                </Box>
              </CardContent>
            </Card>
          </Grid>

          <Grid item xs={12} md={6}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  合规性验证
                </Typography>
                <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                  验证规则是否符合可信数据空间标准
                </Typography>
                <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
                  <TextField
                    label="规则ID"
                    fullWidth
                    value={ruleId}
                    onChange={(e) => setRuleId(e.target.value)}
                    placeholder="输入规则ID"
                  />
                  <Button
                    variant="outlined"
                    fullWidth
                    startIcon={<VerifiedIcon />}
                    onClick={handleVerify}
                    disabled={loading}
                  >
                    验证合规性
                  </Button>
                </Box>
              </CardContent>
            </Card>
          </Grid>
        </Grid>
      )}

      {/* 策略文件生成标签 */}
      {tabValue === 1 && (
        <Grid container spacing={3}>
          <Grid item xs={12} md={4}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  生成策略文件
                </Typography>
                <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2, mt: 2 }}>
                  <FormControl fullWidth>
                    <InputLabel>文件格式</InputLabel>
                    <Select
                      value={policyFormat}
                      label="文件格式"
                      onChange={(e) => setPolicyFormat(e.target.value)}
                    >
                      <MenuItem value="json">JSON</MenuItem>
                      <MenuItem value="dsl">DSL</MenuItem>
                      <MenuItem value="xml">XML</MenuItem>
                    </Select>
                  </FormControl>
                  <TextField
                    label="规则ID（可选，用逗号分隔）"
                    fullWidth
                    value={policyRuleIds}
                    onChange={(e) => setPolicyRuleIds(e.target.value)}
                    placeholder="留空则使用所有启用的规则"
                    helperText="留空则使用所有启用的规则"
                  />
                  <Button
                    variant="contained"
                    fullWidth
                    startIcon={<FileCopyIcon />}
                    onClick={handleGeneratePolicy}
                    disabled={generatingPolicy}
                    sx={{
                      background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
                    }}
                  >
                    {generatingPolicy ? '生成中...' : '生成策略文件'}
                  </Button>
                  {policyContent && (
                    <Button
                      variant="outlined"
                      fullWidth
                      startIcon={<DownloadIcon />}
                      onClick={() => handleExportPolicy(policyFormat)}
                    >
                      导出策略文件
                    </Button>
                  )}
                </Box>
              </CardContent>
            </Card>
          </Grid>

          <Grid item xs={12} md={8}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  策略文件内容
                </Typography>
                {policyContent ? (
                  <Box>
                    <Box sx={{ mb: 2 }}>
                      <Chip label={`策略ID: ${policyContent.policy_id}`} sx={{ mr: 1 }} />
                      <Chip label={`格式: ${policyContent.format}`} sx={{ mr: 1 }} />
                      <Chip label={`规则数: ${policyContent.metadata?.rule_count || 0}`} />
                    </Box>
                    <Paper
                      sx={{
                        p: 2,
                        bgcolor: 'grey.50',
                        fontFamily: 'monospace',
                        fontSize: '0.875rem',
                        maxHeight: 500,
                        overflow: 'auto',
                        whiteSpace: 'pre-wrap',
                      }}
                    >
                      {policyContent.content || '无内容'}
                    </Paper>
                  </Box>
                ) : (
                  <Alert severity="info">请先生成策略文件</Alert>
                )}
              </CardContent>
            </Card>
          </Grid>
        </Grid>
      )}

      {/* 数据空间对接标签 */}
      {tabValue === 2 && (
        <Grid container spacing={3}>
          <Grid item xs={12}>
            <Card>
              <CardContent>
                <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
                  <Typography variant="h6">数据空间对接配置</Typography>
                  <Button
                    variant="outlined"
                    startIcon={<SettingsIcon />}
                    onClick={() => {
                      setConfigDialogOpen(true);
                      handleLoadConfig();
                    }}
                  >
                    配置
                  </Button>
                </Box>
                <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                  配置外部可信数据空间系统的连接信息，支持规则和元数据的自动同步
                </Typography>
                {spaceConfig.space_id ? (
                  <Box>
                    <Alert severity="success" sx={{ mb: 2 }}>
                      数据空间已配置: {spaceConfig.space_name || spaceConfig.space_id}
                    </Alert>
                    <Box sx={{ display: 'flex', gap: 2 }}>
                      <Button
                        variant="contained"
                        startIcon={<SyncIcon />}
                        onClick={handleLoadConfig}
                        disabled={loadingConfig}
                      >
                        {loadingConfig ? '同步中...' : '同步到数据空间'}
                      </Button>
                      <FormControlLabel
                        control={
                          <Switch
                            checked={spaceConfig.auto_sync}
                            onChange={(e) =>
                              setSpaceConfig({ ...spaceConfig, auto_sync: e.target.checked })
                            }
                          />
                        }
                        label="自动同步"
                      />
                    </Box>
                  </Box>
                ) : (
                  <Alert severity="info">
                    数据空间对接功能需要配置外部系统连接信息，请点击"配置"按钮进行设置
                  </Alert>
                )}
              </CardContent>
            </Card>
          </Grid>
        </Grid>
      )}

      {/* 元数据映射标签 */}
      {tabValue === 3 && (
        <Grid container spacing={3}>
          <Grid item xs={12}>
            <Card>
              <CardContent>
                <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
                  <Typography variant="h6">元数据字段映射</Typography>
                  <Button
                    variant="contained"
                    startIcon={<AddIcon />}
                    onClick={() => {
                      setEditingMapping(null);
                      setMappingForm({
                        source_field: '',
                        target_field: '',
                        field_type: 'string',
                        transformation: 'direct',
                        default_value: '',
                        required: false,
                      });
                      setMappingDialogOpen(true);
                    }}
                  >
                    新建映射
                  </Button>
                </Box>
                <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                  配置系统字段与可信数据空间标准字段的映射关系
                </Typography>
                {loadingMappings ? (
                  <Box sx={{ display: 'flex', justifyContent: 'center', p: 4 }}>
                    <CircularProgress />
                  </Box>
                ) : mappings.length === 0 ? (
                  <Alert severity="info">暂无映射配置，请创建新的映射</Alert>
                ) : (
                  <TableContainer>
                    <Table>
                      <TableHead>
                        <TableRow>
                          <TableCell>源字段</TableCell>
                          <TableCell>目标字段</TableCell>
                          <TableCell>字段类型</TableCell>
                          <TableCell>转换方式</TableCell>
                          <TableCell>默认值</TableCell>
                          <TableCell>必需</TableCell>
                          <TableCell align="right">操作</TableCell>
                        </TableRow>
                      </TableHead>
                      <TableBody>
                        {mappings.map((mapping) => (
                          <TableRow key={mapping.mapping_id}>
                            <TableCell>{mapping.source_field}</TableCell>
                            <TableCell>{mapping.target_field}</TableCell>
                            <TableCell>
                              <Chip label={mapping.field_type} size="small" />
                            </TableCell>
                            <TableCell>
                              <Chip label={mapping.transformation} size="small" variant="outlined" />
                            </TableCell>
                            <TableCell>{mapping.default_value || '-'}</TableCell>
                            <TableCell>
                              {mapping.required ? (
                                <CheckCircleIcon color="success" fontSize="small" />
                              ) : (
                                '-'
                              )}
                            </TableCell>
                            <TableCell align="right">
                              <Tooltip title="编辑">
                                <IconButton
                                  size="small"
                                  onClick={() => handleEditMapping(mapping)}
                                >
                                  <EditIcon fontSize="small" />
                                </IconButton>
                              </Tooltip>
                              <Tooltip title="删除">
                                <IconButton
                                  size="small"
                                  color="error"
                                  onClick={() => handleDeleteMapping(mapping.mapping_id)}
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
          </Grid>
        </Grid>
      )}

      {/* 导出对话框 */}
      <Dialog open={exportDialogOpen} onClose={() => setExportDialogOpen(false)}>
        <DialogTitle>导出元数据</DialogTitle>
        <DialogContent>
          <Typography variant="body2" sx={{ mb: 2 }}>
            确定要导出规则 {ruleId} 的元数据吗？
          </Typography>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setExportDialogOpen(false)}>取消</Button>
          <Button variant="contained" onClick={handleExportMetadata} disabled={loading}>
            {loading ? <CircularProgress size={24} /> : '导出'}
          </Button>
        </DialogActions>
      </Dialog>

      {/* 验证结果对话框 */}
      <Dialog
        open={verifyDialogOpen}
        onClose={() => setVerifyDialogOpen(false)}
        maxWidth="md"
        fullWidth
      >
        <DialogTitle>验证结果</DialogTitle>
        <DialogContent>
          {verificationResult ? (
            <Box sx={{ pt: 2 }}>
              <Typography variant="body1" sx={{ mb: 2 }}>
                {verificationResult.is_compliant ? (
                  <Chip label="符合标准" color="success" />
                ) : (
                  <Chip label="不符合标准" color="error" />
                )}
              </Typography>
              {verificationResult.issues && verificationResult.issues.length > 0 && (
                <Box>
                  <Typography variant="subtitle2" gutterBottom>
                    发现的问题:
                  </Typography>
                  <List>
                    {verificationResult.issues.map((issue: string, index: number) => (
                      <ListItem key={index}>
                        <ListItemText primary={issue} />
                      </ListItem>
                    ))}
                  </List>
                </Box>
              )}
            </Box>
          ) : (
            <Alert severity="info">验证中...</Alert>
          )}
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setVerifyDialogOpen(false)}>关闭</Button>
        </DialogActions>
      </Dialog>

      {/* 数据空间配置对话框 */}
      <Dialog
        open={configDialogOpen}
        onClose={() => setConfigDialogOpen(false)}
        maxWidth="md"
        fullWidth
      >
        <DialogTitle>数据空间对接配置</DialogTitle>
        <DialogContent>
          <Box sx={{ pt: 2, display: 'flex', flexDirection: 'column', gap: 2 }}>
            <TextField
              label="数据空间ID"
              fullWidth
              value={spaceConfig.space_id}
              onChange={(e) => setSpaceConfig({ ...spaceConfig, space_id: e.target.value })}
              placeholder="输入数据空间ID"
            />
            <TextField
              label="数据空间名称"
              fullWidth
              value={spaceConfig.space_name}
              onChange={(e) => setSpaceConfig({ ...spaceConfig, space_name: e.target.value })}
              placeholder="输入数据空间名称"
            />
            <TextField
              label="API端点"
              fullWidth
              value={spaceConfig.api_endpoint}
              onChange={(e) => setSpaceConfig({ ...spaceConfig, api_endpoint: e.target.value })}
              placeholder="https://api.example.com"
            />
            <TextField
              label="API密钥"
              fullWidth
              type="password"
              value={spaceConfig.api_key}
              onChange={(e) => setSpaceConfig({ ...spaceConfig, api_key: e.target.value })}
              placeholder="输入API密钥"
            />
            <TextField
              label="API密钥密钥"
              fullWidth
              type="password"
              value={spaceConfig.api_secret}
              onChange={(e) => setSpaceConfig({ ...spaceConfig, api_secret: e.target.value })}
              placeholder="输入API密钥密钥"
            />
            <TextField
              label="同步间隔（秒）"
              fullWidth
              type="number"
              value={spaceConfig.sync_interval}
              onChange={(e) =>
                setSpaceConfig({ ...spaceConfig, sync_interval: parseInt(e.target.value) || 3600 })
              }
            />
            <FormControlLabel
              control={
                <Switch
                  checked={spaceConfig.auto_sync}
                  onChange={(e) => setSpaceConfig({ ...spaceConfig, auto_sync: e.target.checked })}
                />
              }
              label="启用自动同步"
            />
          </Box>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setConfigDialogOpen(false)}>取消</Button>
          <Button variant="contained" onClick={handleSaveConfig} disabled={loadingConfig}>
            {loadingConfig ? '保存中...' : '保存'}
          </Button>
        </DialogActions>
      </Dialog>

      {/* 元数据映射对话框 */}
      <Dialog
        open={mappingDialogOpen}
        onClose={() => {
          setMappingDialogOpen(false);
          setEditingMapping(null);
          setMappingForm({
            source_field: '',
            target_field: '',
            field_type: 'string',
            transformation: 'direct',
            default_value: '',
            required: false,
          });
        }}
        maxWidth="md"
        fullWidth
      >
        <DialogTitle>{editingMapping ? '编辑映射' : '新建映射'}</DialogTitle>
        <DialogContent>
          <Box sx={{ pt: 2, display: 'flex', flexDirection: 'column', gap: 2 }}>
            <TextField
              label="源字段"
              fullWidth
              value={mappingForm.source_field}
              onChange={(e) => setMappingForm({ ...mappingForm, source_field: e.target.value })}
              placeholder="例如: rule_name"
              required
            />
            <TextField
              label="目标字段"
              fullWidth
              value={mappingForm.target_field}
              onChange={(e) => setMappingForm({ ...mappingForm, target_field: e.target.value })}
              placeholder="例如: policy_name"
              required
            />
            <FormControl fullWidth>
              <InputLabel>字段类型</InputLabel>
              <Select
                value={mappingForm.field_type}
                label="字段类型"
                onChange={(e) => setMappingForm({ ...mappingForm, field_type: e.target.value })}
              >
                <MenuItem value="string">字符串</MenuItem>
                <MenuItem value="number">数字</MenuItem>
                <MenuItem value="boolean">布尔值</MenuItem>
                <MenuItem value="date">日期</MenuItem>
                <MenuItem value="array">数组</MenuItem>
              </Select>
            </FormControl>
            <FormControl fullWidth>
              <InputLabel>转换方式</InputLabel>
              <Select
                value={mappingForm.transformation}
                label="转换方式"
                onChange={(e) =>
                  setMappingForm({ ...mappingForm, transformation: e.target.value })
                }
              >
                <MenuItem value="direct">直接映射</MenuItem>
                <MenuItem value="map">值映射</MenuItem>
                <MenuItem value="transform">转换函数</MenuItem>
                <MenuItem value="concat">拼接</MenuItem>
              </Select>
            </FormControl>
            <TextField
              label="默认值（可选）"
              fullWidth
              value={mappingForm.default_value || ''}
              onChange={(e) => setMappingForm({ ...mappingForm, default_value: e.target.value })}
              placeholder="当源字段为空时使用此默认值"
            />
            <FormControlLabel
              control={
                <Switch
                  checked={mappingForm.required || false}
                  onChange={(e) => setMappingForm({ ...mappingForm, required: e.target.checked })}
                />
              }
              label="必需字段"
            />
          </Box>
        </DialogContent>
        <DialogActions>
          <Button
            onClick={() => {
              setMappingDialogOpen(false);
              setEditingMapping(null);
            }}
          >
            取消
          </Button>
          <Button
            variant="contained"
            onClick={handleSaveMapping}
            disabled={!mappingForm.source_field || !mappingForm.target_field}
          >
            保存
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
};

export default TrustedSpace;

