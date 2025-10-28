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
  Info,
  Security as SecurityIcon,
  AttachMoney as Money,
  Person as PersonIcon
} from '@mui/icons-material';
import { Socket } from 'socket.io-client';
interface PCIData {
  compliance_level: string;
  compliance_score: number;
  risk_level: string;
  violations: Array<{
    requirement_id: string;
    title: string;
    severity: string;
    description: string;
    remediation: string;
  }>;
  recommendations: string[];
}

interface AMLData {
  alerts: Array<{
    alert_id: string;
    alert_type: string;
    risk_level: string;
    risk_score: number;
    description: string;
    suspicious_activities: string[];
  }>;
  risk_assessment: {
    overall_risk_level: string;
    risk_score: number;
    alert_count: number;
    critical_alerts: number;
  };
}

interface KYCData {
  verification_status: string;
  risk_level: string;
  documents_verified: Array<{
    document_type: string;
    document_number: string;
    is_valid: boolean;
    confidence_score: number;
  }>;
  verification_method: string;
  expiry_date: string;
}

interface FinancialComplianceProps {
  documentId?: string;
  onAnalysisComplete?: (results: any) => void;
  onError?: (error: string) => void;
}

const FinancialCompliance: React.FC<FinancialComplianceProps> = ({
  documentId,
  onAnalysisComplete,
  onError
}) => {
  const [activeTab, setActiveTab] = useState(0);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [pciData, setPciData] = useState<PCIData | null>(null);
  const [amlData, setAmlData] = useState<AMLData | null>(null);
  const [kycData, setKycData] = useState<KYCData | null>(null);
  const [showDetails, setShowDetails] = useState(false);
  const [selectedAnalysis, setSelectedAnalysis] = useState<any>(null);

  // 模拟数据
  const mockPciData: PCIData = {
    compliance_level: "mostly_compliant",
    compliance_score: 82.5,
    risk_level: "medium",
    violations: [
      {
        requirement_id: "1",
        title: "安装和维护防火墙配置",
        severity: "high",
        description: "缺乏防火墙配置标准",
        remediation: "实施防火墙配置标准，禁止直接公共访问"
      },
      {
        requirement_id: "3",
        title: "保护存储的持卡人数据",
        severity: "critical",
        description: "未加密存储持卡人数据",
        remediation: "加密存储的持卡人数据，保护加密密钥"
      }
    ],
    recommendations: [
      "实施防火墙配置标准",
      "加密存储的持卡人数据",
      "加强访问控制措施",
      "建立安全监控机制"
    ]
  };

  const mockAmlData: AMLData = {
    alerts: [
      {
        alert_id: "aml_001",
        alert_type: "suspicious_transaction",
        risk_level: "high",
        risk_score: 8.5,
        description: "检测到大额现金交易",
        suspicious_activities: ["大额现金交易: $15,000"]
      },
      {
        alert_id: "aml_002",
        alert_type: "structuring",
        risk_level: "high",
        risk_score: 9.0,
        description: "检测到结构化活动",
        suspicious_activities: ["结构化活动: 5笔交易"]
      }
    ],
    risk_assessment: {
      overall_risk_level: "high",
      risk_score: 8.75,
      alert_count: 2,
      critical_alerts: 0
    }
  };

  const mockKycData: KYCData = {
    verification_status: "verified",
    risk_level: "medium",
    documents_verified: [
      {
        document_type: "passport",
        document_number: "AB1234567",
        is_valid: true,
        confidence_score: 95.0
      },
      {
        document_type: "driver_license",
        document_number: "DL9876543",
        is_valid: true,
        confidence_score: 88.0
      }
    ],
    verification_method: "document_verification",
    expiry_date: "2025-12-31"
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
      setPciData(mockPciData);
      setAmlData(mockAmlData);
      setKycData(mockKycData);

      if (onAnalysisComplete) {
        onAnalysisComplete({
          pci: mockPciData,
          aml: mockAmlData,
          kyc: mockKycData
        });
      }
    } catch (err) {
      const errorMessage = '金融合规分析失败';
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

  const renderPCICompliance = () => (
    <Box>
      <Grid container spacing={3}>
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                PCI DSS合规评分
              </Typography>
              <Box display="flex" alignItems="center" mb={2}>
                <Typography variant="h3" color={getComplianceColor(pciData?.compliance_score || 0)}>
                  {pciData?.compliance_score || 0}%
                </Typography>
                <Box ml={2}>
                  <Chip
                    label={pciData?.compliance_level || 'unknown'}
                    color={pciData?.compliance_score && pciData.compliance_score >= 70 ? 'success' : 'error'}
                    size="small"
                  />
                </Box>
              </Box>
              <Typography variant="body2" color="text.secondary">
                风险级别: {pciData?.risk_level || 'unknown'}
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                PCI要求概览
              </Typography>
              <Box display="flex" justifyContent="space-between" mb={1}>
                <Typography>合规要求</Typography>
                <Typography>10/12</Typography>
              </Box>
              <Box display="flex" justifyContent="space-between" mb={1}>
                <Typography>安全措施</Typography>
                <Typography>8/10</Typography>
              </Box>
              <Box display="flex" justifyContent="space-between">
                <Typography>违规项目</Typography>
                <Typography color="error">{pciData?.violations.length || 0}</Typography>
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
                      <TableCell>要求ID</TableCell>
                      <TableCell>标题</TableCell>
                      <TableCell>严重程度</TableCell>
                      <TableCell>描述</TableCell>
                      <TableCell>修复建议</TableCell>
                      <TableCell>操作</TableCell>
                    </TableRow>
                  </TableHead>
                  <TableBody>
                    {pciData?.violations.map((violation, index) => (
                      <TableRow key={index}>
                        <TableCell>{violation.requirement_id}</TableCell>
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

  const renderAMLDetection = () => (
    <Box>
      <Grid container spacing={3}>
        <Grid item xs={12} md={4}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                反洗钱风险评分
              </Typography>
              <Box display="flex" alignItems="center" mb={2}>
                <Typography variant="h3" color={getRiskColor(amlData?.risk_assessment.overall_risk_level || 'unknown')}>
                  {amlData?.risk_assessment.risk_score || 0}
                </Typography>
                <Box ml={2}>
                  <Chip
                    label={amlData?.risk_assessment.overall_risk_level || 'unknown'}
                    style={{ backgroundColor: getRiskColor(amlData?.risk_assessment.overall_risk_level || 'unknown') }}
                    size="small"
                  />
                </Box>
              </Box>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={8}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                告警统计
              </Typography>
              <Grid container spacing={2}>
                <Grid item xs={3}>
                  <Box textAlign="center">
                    <Typography variant="h4" color="error">
                      {amlData?.risk_assessment.alert_count || 0}
                    </Typography>
                    <Typography variant="body2">总告警</Typography>
                  </Box>
                </Grid>
                <Grid item xs={3}>
                  <Box textAlign="center">
                    <Typography variant="h4" color="error">
                      {amlData?.risk_assessment.critical_alerts || 0}
                    </Typography>
                    <Typography variant="body2">严重告警</Typography>
                  </Box>
                </Grid>
                <Grid item xs={3}>
                  <Box textAlign="center">
                    <Typography variant="h4" color="warning.main">
                      {amlData?.alerts.filter(alert => alert.risk_level === 'high').length || 0}
                    </Typography>
                    <Typography variant="body2">高风险</Typography>
                  </Box>
                </Grid>
                <Grid item xs={3}>
                  <Box textAlign="center">
                    <Typography variant="h4" color="info.main">
                      {amlData?.alerts.filter(alert => alert.risk_level === 'medium').length || 0}
                    </Typography>
                    <Typography variant="body2">中风险</Typography>
                  </Box>
                </Grid>
              </Grid>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                告警详情
              </Typography>
              <TableContainer>
                <Table>
                  <TableHead>
                    <TableRow>
                      <TableCell>告警ID</TableCell>
                      <TableCell>类型</TableCell>
                      <TableCell>风险级别</TableCell>
                      <TableCell>风险评分</TableCell>
                      <TableCell>描述</TableCell>
                      <TableCell>可疑活动</TableCell>
                    </TableRow>
                  </TableHead>
                  <TableBody>
                    {amlData?.alerts.map((alert, index) => (
                      <TableRow key={index}>
                        <TableCell>{alert.alert_id}</TableCell>
                        <TableCell>{alert.alert_type}</TableCell>
                        <TableCell>
                          <Chip
                            label={alert.risk_level}
                            style={{ backgroundColor: getRiskColor(alert.risk_level) }}
                            size="small"
                          />
                        </TableCell>
                        <TableCell>{alert.risk_score}</TableCell>
                        <TableCell>{alert.description}</TableCell>
                        <TableCell>
                          <Box>
                            {alert.suspicious_activities.map((activity, idx) => (
                              <Chip
                                key={idx}
                                label={activity}
                                size="small"
                                style={{ margin: '2px' }}
                              />
                            ))}
                          </Box>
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

  const renderKYCVerification = () => (
    <Box>
      <Grid container spacing={3}>
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                KYC验证状态
              </Typography>
              <Box display="flex" alignItems="center" mb={2}>
                <Typography variant="h4" mr={2}>
                  {kycData?.verification_status === 'verified' ? (
                    <CheckCircle color="success" />
                  ) : (
                    <ErrorIcon color="error" />
                  )}
                </Typography>
                <Box>
                  <Typography variant="h6">
                    {kycData?.verification_status === 'verified' ? '已验证' : '未验证'}
                  </Typography>
                  <Chip
                    label={kycData?.risk_level || 'unknown'}
                    style={{ backgroundColor: getRiskColor(kycData?.risk_level || 'unknown') }}
                    size="small"
                  />
                </Box>
              </Box>
              <Typography variant="body2" color="text.secondary">
                验证方法: {kycData?.verification_method || 'unknown'}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                有效期: {kycData?.expiry_date || 'unknown'}
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                文档验证概览
              </Typography>
              <Box display="flex" justifyContent="space-between" mb={1}>
                <Typography>已验证文档</Typography>
                <Typography>{kycData?.documents_verified.length || 0}</Typography>
              </Box>
              <Box display="flex" justifyContent="space-between" mb={1}>
                <Typography>有效文档</Typography>
                <Typography color="success.main">
                  {kycData?.documents_verified.filter(doc => doc.is_valid).length || 0}
                </Typography>
              </Box>
              <Box display="flex" justifyContent="space-between">
                <Typography>平均置信度</Typography>
                <Typography>
                  {kycData?.documents_verified.length > 0 
                    ? Math.round(kycData.documents_verified.reduce((sum, doc) => sum + doc.confidence_score, 0) / kycData.documents_verified.length)
                    : 0}%
                </Typography>
              </Box>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                文档验证详情
              </Typography>
              <TableContainer>
                <Table>
                  <TableHead>
                    <TableRow>
                      <TableCell>文档类型</TableCell>
                      <TableCell>文档号</TableCell>
                      <TableCell>状态</TableCell>
                      <TableCell>置信度</TableCell>
                      <TableCell>操作</TableCell>
                    </TableRow>
                  </TableHead>
                  <TableBody>
                    {kycData?.documents_verified.map((document, index) => (
                      <TableRow key={index}>
                        <TableCell>{document.document_type}</TableCell>
                        <TableCell>{document.document_number}</TableCell>
                        <TableCell>
                          {document.is_valid ? (
                            <CheckCircle color="success" />
                          ) : (
                            <ErrorIcon color="error" />
                          )}
                        </TableCell>
                        <TableCell>{document.confidence_score}%</TableCell>
                        <TableCell>
                          <Button
                            size="small"
                            onClick={() => handleViewDetails(document)}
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
          { title: 'PCI DSS建议', recommendations: pciData?.recommendations || [] },
          { title: '反洗钱建议', recommendations: [
            '加强客户尽职调查',
            '实施增强监控',
            '定期审查客户活动',
            '建立可疑交易报告机制'
          ]},
          { title: 'KYC建议', recommendations: [
            '定期更新客户信息',
            '加强文档验证',
            '实施持续监控',
            '建立风险评估机制'
          ]}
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
          金融合规分析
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
        <Tab label="PCI DSS合规" icon={<SecurityIcon />} />
        <Tab label="反洗钱检测" icon={<Money />} />
        <Tab label="KYC验证" icon={<PersonIcon />} />
        <Tab label="建议措施" icon={<WarningIcon />} />
      </Tabs>

      {activeTab === 0 && renderPCICompliance()}
      {activeTab === 1 && renderAMLDetection()}
      {activeTab === 2 && renderKYCVerification()}
      {activeTab === 3 && renderRecommendations()}

      <Dialog open={showDetails} onClose={() => setShowDetails(false)} maxWidth="md" fullWidth>
        <DialogTitle>分析详情</DialogTitle>
        <DialogContent>
          {selectedAnalysis && (
            <Box>
              <Typography variant="h6" gutterBottom>
                {selectedAnalysis.title || selectedAnalysis.description || '详情信息'}
              </Typography>
              <Typography variant="body1">
                {selectedAnalysis.description || selectedAnalysis.remediation || '暂无详细描述'}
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

export default FinancialCompliance;
