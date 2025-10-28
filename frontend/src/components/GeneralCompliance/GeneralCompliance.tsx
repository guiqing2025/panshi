import React, { useState, useEffect, useCallback, useRef } from 'react';
import {
  Box,
  Typography,
  Card,
  CardContent,
  CardHeader,
  CardActions,
  Grid,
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
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  FormGroup,
  FormControlLabel,
  Checkbox,
  TableContainer,
  Table,
  TableHead,
  TableRow,
  TableCell,
  TableBody,
  TablePagination,
  Tabs,
  Tab,
  Collapse
} from '@mui/material';
import {
  Error as ErrorIcon,
  Warning as WarningIcon,
  Info as InfoIcon,
  Check as CheckIcon,
  CheckCircle,
  TrendingUp as TrendingUpIcon,
  TrendingDown as TrendingDownIcon,
  TrendingFlat as TrendingFlatIcon,
  BarChart as BarChartIcon,
  PieChart as PieChartIcon,
  GetApp as GetAppIcon,
  Settings as SettingsIcon,
  Refresh as RefreshIcon,
  Download as DownloadIcon,
  Cancel as CancelIcon,
  Upload as UploadIcon,
  Delete as DeleteIcon,
  Public,
  Gavel,
  NetworkCheck,
  Schedule as ScheduleIcon,
  Info
} from '@mui/icons-material';
import { Socket } from 'socket.io-client';
interface GDPRData {
  compliance_level: string;
  compliance_score: number;
  risk_level: string;
  violations: Array<{
    article_id: string;
    title: string;
    severity: string;
    description: string;
    remediation: string;
  }>;
  recommendations: string[];
}

interface PIPLData {
  compliance_level: string;
  compliance_score: number;
  risk_level: string;
  violations: Array<{
    article_id: string;
    title: string;
    severity: string;
    description: string;
    remediation: string;
  }>;
  recommendations: string[];
}

interface CybersecurityData {
  compliance_level: string;
  compliance_score: number;
  risk_level: string;
  violations: Array<{
    article_id: string;
    title: string;
    severity: string;
    description: string;
    remediation: string;
  }>;
  recommendations: string[];
}

interface GeneralComplianceProps {
  documentId?: string;
  onAnalysisComplete?: (results: any) => void;
  onError?: (error: string) => void;
}

const GeneralCompliance: React.FC<GeneralComplianceProps> = ({
  documentId,
  onAnalysisComplete,
  onError
}) => {
  const [activeTab, setActiveTab] = useState(0);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [gdprData, setGdprData] = useState<GDPRData | null>(null);
  const [piplData, setPiplData] = useState<PIPLData | null>(null);
  const [cybersecurityData, setCybersecurityData] = useState<CybersecurityData | null>(null);
  const [showDetails, setShowDetails] = useState(false);
  const [selectedAnalysis, setSelectedAnalysis] = useState<any>(null);

  // 模拟数据
  const mockGdprData: GDPRData = {
    compliance_level: "mostly_compliant",
    compliance_score: 85.5,
    risk_level: "medium",
    violations: [
      {
        article_id: "5",
        title: "数据处理原则",
        severity: "high",
        description: "缺乏数据处理原则相关措施",
        remediation: "实施数据处理原则，确保合法、公平、透明"
      },
      {
        article_id: "32",
        title: "处理的安全性",
        severity: "critical",
        description: "缺乏处理安全性措施",
        remediation: "加强处理安全性措施"
      }
    ],
    recommendations: [
      "实施数据处理原则",
      "加强处理安全性",
      "建立数据保护设计",
      "完善同意管理机制"
    ]
  };

  const mockPiplData: PIPLData = {
    compliance_level: "partially_compliant",
    compliance_score: 72.0,
    risk_level: "medium",
    violations: [
      {
        article_id: "5",
        title: "个人信息处理原则",
        severity: "high",
        description: "缺乏个人信息处理原则相关措施",
        remediation: "实施个人信息处理原则，确保合法、正当、必要"
      },
      {
        article_id: "17",
        title: "个人信息处理者的义务",
        severity: "medium",
        description: "缺乏个人信息处理者义务相关措施",
        remediation: "履行个人信息处理者义务"
      }
    ],
    recommendations: [
      "实施个人信息处理原则",
      "履行个人信息处理者义务",
      "进行个人信息保护影响评估",
      "建立个人信息保护机制"
    ]
  };

  const mockCybersecurityData: CybersecurityData = {
    compliance_level: "mostly_compliant",
    compliance_score: 78.0,
    risk_level: "medium",
    violations: [
      {
        article_id: "21",
        title: "网络安全等级保护",
        severity: "high",
        description: "缺乏网络安全等级保护相关措施",
        remediation: "实施网络安全等级保护制度"
      },
      {
        article_id: "25",
        title: "网络安全事件应急",
        severity: "medium",
        description: "缺乏网络安全事件应急相关措施",
        remediation: "建立网络安全事件应急机制"
      }
    ],
    recommendations: [
      "实施网络安全等级保护制度",
      "建立网络安全事件应急机制",
      "加强网络安全措施",
      "建立持续监控机制"
    ]
  };

  useEffect(() => {
    if (documentId) {
      performAnalysis();
    }
  }, [documentId]);

  const performAnalysis = async () => {
    setLoading(true);
    setError(null);

    try {
      // 模拟API调用
      await new Promise(resolve => setTimeout(resolve, 2000));

      // 设置模拟数据
      setGdprData(mockGdprData);
      setPiplData(mockPiplData);
      setCybersecurityData(mockCybersecurityData);

      if (onAnalysisComplete) {
        onAnalysisComplete({
          gdpr: mockGdprData,
          pipl: mockPiplData,
          cybersecurity: mockCybersecurityData
        });
      }
    } catch (err) {
      const errorMessage = '通用合规分析失败';
      setError(errorMessage);
      if (onError) {
        onError(errorMessage);
      }
    } finally {
      setLoading(false);
    }
  };

  const handleTabChange = (event: React.SyntheticEvent, newValue: number) => {
    setActiveTab(newValue);
  };

  const handleViewDetails = (analysis: any) => {
    setSelectedAnalysis(analysis);
    setShowDetails(true);
  };

  const getComplianceColor = (score: number) => {
    if (score >= 90) return '#4caf50';
    if (score >= 70) return '#ff9800';
    return '#f44336';
  };

  const getRiskColor = (level: string) => {
    switch (level) {
      case 'low': return '#4caf50';
      case 'medium': return '#ff9800';
      case 'high': return '#ff5722';
      case 'critical': return '#f44336';
      default: return '#757575';
    }
  };

  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case 'critical': return '#f44336';
      case 'high': return '#ff5722';
      case 'medium': return '#ff9800';
      case 'low': return '#4caf50';
      default: return '#757575';
    }
  };

  const renderGDPRCompliance = () => (
    <Box>
      <Grid container spacing={3}>
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                GDPR合规评分
              </Typography>
              <Box display="flex" alignItems="center" mb={2}>
                <Typography variant="h3" color={getComplianceColor(gdprData?.compliance_score || 0)}>
                  {gdprData?.compliance_score || 0}%
                </Typography>
                <Box ml={2}>
                  <Chip
                    label={gdprData?.compliance_level || 'unknown'}
                    color={gdprData?.compliance_score && gdprData.compliance_score >= 70 ? 'success' : 'error'}
                    size="small"
                  />
                </Box>
              </Box>
              <Typography variant="body2" color="text.secondary">
                风险级别: {gdprData?.risk_level || 'unknown'}
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                GDPR要求概览
              </Typography>
              <Box display="flex" justifyContent="space-between" mb={1}>
                <Typography>合规要求</Typography>
                <Typography>8/10</Typography>
              </Box>
              <Box display="flex" justifyContent="space-between" mb={1}>
                <Typography>数据保护措施</Typography>
                <Typography>6/8</Typography>
              </Box>
              <Box display="flex" justifyContent="space-between">
                <Typography>违规项目</Typography>
                <Typography color="error">{gdprData?.violations.length || 0}</Typography>
              </Box>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                违规详情
              </Typography>
              <TableContainer>
                <Table>
                  <TableHead>
                    <TableRow>
                      <TableCell>条款ID</TableCell>
                      <TableCell>标题</TableCell>
                      <TableCell>严重程度</TableCell>
                      <TableCell>描述</TableCell>
                      <TableCell>修复建议</TableCell>
                      <TableCell>操作</TableCell>
                    </TableRow>
                  </TableHead>
                  <TableBody>
                    {gdprData?.violations.map((violation, index) => (
                      <TableRow key={index}>
                        <TableCell>{violation.article_id}</TableCell>
                        <TableCell>{violation.title}</TableCell>
                        <TableCell>
                          <Chip
                            label={violation.severity}
                            color={violation.severity === 'critical' ? 'error' : 'warning'}
                            size="small"
                          />
                        </TableCell>
                        <TableCell>{violation.description}</TableCell>
                        <TableCell>{violation.remediation}</TableCell>
                        <TableCell>
                          <Button
                            size="small"
                            onClick={() => handleViewDetails(violation)}
                          >
                            查看详情
                          </Button>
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
    </Box>
  );

  const renderPIPLCompliance = () => (
    <Box>
      <Grid container spacing={3}>
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                个保法合规评分
              </Typography>
              <Box display="flex" alignItems="center" mb={2}>
                <Typography variant="h3" color={getComplianceColor(piplData?.compliance_score || 0)}>
                  {piplData?.compliance_score || 0}%
                </Typography>
                <Box ml={2}>
                  <Chip
                    label={piplData?.compliance_level || 'unknown'}
                    color={piplData?.compliance_score && piplData.compliance_score >= 70 ? 'success' : 'error'}
                    size="small"
                  />
                </Box>
              </Box>
              <Typography variant="body2" color="text.secondary">
                风险级别: {piplData?.risk_level || 'unknown'}
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                个保法要求概览
              </Typography>
              <Box display="flex" justifyContent="space-between" mb={1}>
                <Typography>合规要求</Typography>
                <Typography>6/8</Typography>
              </Box>
              <Box display="flex" justifyContent="space-between" mb={1}>
                <Typography>个人信息保护措施</Typography>
                <Typography>5/7</Typography>
              </Box>
              <Box display="flex" justifyContent="space-between">
                <Typography>违规项目</Typography>
                <Typography color="error">{piplData?.violations.length || 0}</Typography>
              </Box>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                违规详情
              </Typography>
              <TableContainer>
                <Table>
                  <TableHead>
                    <TableRow>
                      <TableCell>条款ID</TableCell>
                      <TableCell>标题</TableCell>
                      <TableCell>严重程度</TableCell>
                      <TableCell>描述</TableCell>
                      <TableCell>修复建议</TableCell>
                      <TableCell>操作</TableCell>
                    </TableRow>
                  </TableHead>
                  <TableBody>
                    {piplData?.violations.map((violation, index) => (
                      <TableRow key={index}>
                        <TableCell>{violation.article_id}</TableCell>
                        <TableCell>{violation.title}</TableCell>
                        <TableCell>
                          <Chip
                            label={violation.severity}
                            color={violation.severity === 'critical' ? 'error' : 'warning'}
                            size="small"
                          />
                        </TableCell>
                        <TableCell>{violation.description}</TableCell>
                        <TableCell>{violation.remediation}</TableCell>
                        <TableCell>
                          <Button
                            size="small"
                            onClick={() => handleViewDetails(violation)}
                          >
                            查看详情
                          </Button>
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
    </Box>
  );

  const renderCybersecurityCompliance = () => (
    <Box>
      <Grid container spacing={3}>
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                网络安全法合规评分
              </Typography>
              <Box display="flex" alignItems="center" mb={2}>
                <Typography variant="h3" color={getComplianceColor(cybersecurityData?.compliance_score || 0)}>
                  {cybersecurityData?.compliance_score || 0}%
                </Typography>
                <Box ml={2}>
                  <Chip
                    label={cybersecurityData?.compliance_level || 'unknown'}
                    color={cybersecurityData?.compliance_score && cybersecurityData.compliance_score >= 70 ? 'success' : 'error'}
                    size="small"
                  />
                </Box>
              </Box>
              <Typography variant="body2" color="text.secondary">
                风险级别: {cybersecurityData?.risk_level || 'unknown'}
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                网络安全法要求概览
              </Typography>
              <Box display="flex" justifyContent="space-between" mb={1}>
                <Typography>合规要求</Typography>
                <Typography>7/9</Typography>
              </Box>
              <Box display="flex" justifyContent="space-between" mb={1}>
                <Typography>网络安全措施</Typography>
                <Typography>6/8</Typography>
              </Box>
              <Box display="flex" justifyContent="space-between">
                <Typography>违规项目</Typography>
                <Typography color="error">{cybersecurityData?.violations.length || 0}</Typography>
              </Box>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                违规详情
              </Typography>
              <TableContainer>
                <Table>
                  <TableHead>
                    <TableRow>
                      <TableCell>条款ID</TableCell>
                      <TableCell>标题</TableCell>
                      <TableCell>严重程度</TableCell>
                      <TableCell>描述</TableCell>
                      <TableCell>修复建议</TableCell>
                      <TableCell>操作</TableCell>
                    </TableRow>
                  </TableHead>
                  <TableBody>
                    {cybersecurityData?.violations.map((violation, index) => (
                      <TableRow key={index}>
                        <TableCell>{violation.article_id}</TableCell>
                        <TableCell>{violation.title}</TableCell>
                        <TableCell>
                          <Chip
                            label={violation.severity}
                            color={violation.severity === 'critical' ? 'error' : 'warning'}
                            size="small"
                          />
                        </TableCell>
                        <TableCell>{violation.description}</TableCell>
                        <TableCell>{violation.remediation}</TableCell>
                        <TableCell>
                          <Button
                            size="small"
                            onClick={() => handleViewDetails(violation)}
                          >
                            查看详情
                          </Button>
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
    </Box>
  );

  const renderRecommendations = () => (
    <Box>
      <Grid container spacing={3}>
        {[
          { title: 'GDPR建议', recommendations: gdprData?.recommendations || [] },
          { title: '个保法建议', recommendations: piplData?.recommendations || [] },
          { title: '网络安全法建议', recommendations: cybersecurityData?.recommendations || [] }
        ].map((section, index) => (
          <Grid item xs={12} md={4} key={index}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  {section.title}
                </Typography>
                <List>
                  {section.recommendations.map((recommendation, idx) => (
                    <ListItem key={idx}>
                      <ListItemIcon>
                        <Info color="primary" />
                      </ListItemIcon>
                      <ListItemText primary={recommendation} />
                    </ListItem>
                  ))}
                </List>
              </CardContent>
            </Card>
          </Grid>
        ))}
      </Grid>
    </Box>
  );

  if (loading) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight={400}>
        <CircularProgress />
      </Box>
    );
  }

  if (error) {
    return (
      <Alert severity="error" action={
        <Button color="inherit" size="small" onClick={performAnalysis}>
          重试
        </Button>
      }>
        {error}
      </Alert>
    );
  }

  return (
    <Box>
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={3}>
        <Typography variant="h4" component="h1">
          通用合规分析
        </Typography>
        <Box>
          <Button
            variant="outlined"
            startIcon={<RefreshIcon />}
            onClick={performAnalysis}
            sx={{ mr: 1 }}
          >
            重新分析
          </Button>
          <Button
            variant="contained"
            startIcon={<DownloadIcon />}
            onClick={() => {/* 导出功能 */}}
          >
            导出报告
          </Button>
        </Box>
      </Box>

      <Tabs value={activeTab} onChange={handleTabChange} sx={{ mb: 3 }}>
        <Tab label="GDPR合规" icon={<Public />} />
        <Tab label="个保法合规" icon={<Gavel />} />
        <Tab label="网络安全法合规" icon={<NetworkCheck />} />
        <Tab label="建议措施" icon={<WarningIcon />} />
      </Tabs>

      {activeTab === 0 && renderGDPRCompliance()}
      {activeTab === 1 && renderPIPLCompliance()}
      {activeTab === 2 && renderCybersecurityCompliance()}
      {activeTab === 3 && renderRecommendations()}

      <Dialog open={showDetails} onClose={() => setShowDetails(false)} maxWidth="md" fullWidth>
        <DialogTitle>分析详情</DialogTitle>
        <DialogContent>
          {selectedAnalysis && (
            <Box>
              <Typography variant="h6" gutterBottom>
                {selectedAnalysis.title || '详情信息'}
              </Typography>
              <Typography variant="body1">
                {selectedAnalysis.description || '暂无详细描述'}
              </Typography>
            </Box>
          )}
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setShowDetails(false)}>关闭</Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
};

export default GeneralCompliance;
