import React, { useState, useEffect } from 'react';
import {
  Box,
  Typography,
  Card,
  CardContent,
  Grid,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Chip,
  Button,
  Alert,
  CircularProgress,
  Tabs,
  Tab,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  List,
  ListItem,
  ListItemIcon,
  ListItemText,
  Tooltip,
  IconButton,
  Paper
} from '@mui/material';
import {
  Security as SecurityIcon,
  Assessment as AssessmentIcon,
  Warning as WarningIcon,
  CheckCircle as CheckCircleIcon,
  Error as ErrorIcon,
  Visibility as VisibilityIcon,
  Refresh as RefreshIcon,
  Download as DownloadIcon,
  Info as InfoIcon,
  CheckCircle,
  Info
} from '@mui/icons-material';
interface HIPAAComplianceData {
  compliance_level: string;
  compliance_score: number;
  risk_level: string;
  violations: Array<{
    requirement_id: string;
    title: string;
    severity: string;
    description: string;
  }>;
  recommendations: string[];
}

interface PrivacyProtectionData {
  risk_level: string;
  risk_score: number;
  sensitive_data_found: Array<{
    type: string;
    content: string;
    risk_level: string;
    protection_required: string;
  }>;
  protection_assessment: {
    access_control: { score: number; status: string };
    data_encryption: { score: number; status: string };
    audit_logging: { score: number; status: string };
    consent_management: { score: number; status: string };
  };
  recommendations: string[];
}

interface DataClassificationData {
  classification_results: Array<{
    data_category: string;
    sensitivity_level: string;
    data_content: string;
    access_controls: string[];
    encryption_required: boolean;
    audit_required: boolean;
  }>;
  overall_sensitivity_level: string;
  classification_confidence: number;
  risk_assessment: {
    risk_level: string;
    risk_score: number;
  };
}

interface HealthcareComplianceProps {
  documentId?: string;
  onAnalysisComplete?: (results: any) => void;
  onError?: (error: string) => void;
}

const HealthcareCompliance: React.FC<HealthcareComplianceProps> = ({
  documentId,
  onAnalysisComplete,
  onError
}) => {
  const [activeTab, setActiveTab] = useState(0);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [hipaaData, setHipaaData] = useState<HIPAAComplianceData | null>(null);
  const [privacyData, setPrivacyData] = useState<PrivacyProtectionData | null>(null);
  const [classificationData, setClassificationData] = useState<DataClassificationData | null>(null);
  const [showDetails, setShowDetails] = useState(false);
  const [selectedAnalysis, setSelectedAnalysis] = useState<any>(null);

  // 模拟数据
  const mockHipaaData: HIPAAComplianceData = {
    compliance_level: "mostly_compliant",
    compliance_score: 78.5,
    risk_level: "medium",
    violations: [
      {
        requirement_id: "164.308",
        title: "管理保障措施",
        severity: "high",
        description: "缺乏适当的安全官员指定"
      },
      {
        requirement_id: "164.312",
        title: "技术保障措施",
        severity: "medium",
        description: "访问控制措施需要加强"
      }
    ],
    recommendations: [
      "指定专门的安全官员",
      "实施基于角色的访问控制",
      "加强数据传输加密",
      "建立安全事件响应程序"
    ]
  };

  const mockPrivacyData: PrivacyProtectionData = {
    risk_level: "medium",
    risk_score: 45.2,
    sensitive_data_found: [
      {
        type: "patient_identifier",
        content: "123-45-6789",
        risk_level: "critical",
        protection_required: "anonymous"
      },
      {
        type: "medical_condition",
        content: "Diabetes Type 2",
        risk_level: "high",
        protection_required: "de_identified"
      }
    ],
    protection_assessment: {
      access_control: { score: 65, status: "inadequate" },
      data_encryption: { score: 80, status: "adequate" },
      audit_logging: { score: 45, status: "inadequate" },
      consent_management: { score: 70, status: "adequate" }
    },
    recommendations: [
      "加强访问控制措施",
      "实施数据匿名化",
      "建立审计日志系统",
      "完善患者同意管理"
    ]
  };

  const mockClassificationData: DataClassificationData = {
    classification_results: [
      {
        data_category: "patient_identifiers",
        sensitivity_level: "top_secret",
        data_content: "Patient ID: 12345",
        access_controls: ["strict_authentication", "role_based_access"],
        encryption_required: true,
        audit_required: true
      },
      {
        data_category: "medical_records",
        sensitivity_level: "restricted",
        data_content: "Medical History: Hypertension",
        access_controls: ["authentication", "role_based_access"],
        encryption_required: true,
        audit_required: true
      }
    ],
    overall_sensitivity_level: "restricted",
    classification_confidence: 0.85,
    risk_assessment: {
      risk_level: "medium",
      risk_score: 35.0
    }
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
      setHipaaData(mockHipaaData);
      setPrivacyData(mockPrivacyData);
      setClassificationData(mockClassificationData);

      if (onAnalysisComplete) {
        onAnalysisComplete({
          hipaa: mockHipaaData,
          privacy: mockPrivacyData,
          classification: mockClassificationData
        });
      }
    } catch (err) {
      const errorMessage = '医疗合规分析失败';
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
      case 'minimal': return '#4caf50';
      case 'low': return '#8bc34a';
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

  const renderHIPAACompliance = () => (
    <Box>
      <Grid container spacing={3}>
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                HIPAA合规评分
              </Typography>
              <Box display="flex" alignItems="center" mb={2}>
                <Typography variant="h3" color={getComplianceColor(hipaaData?.compliance_score || 0)}>
                  {hipaaData?.compliance_score || 0}%
                </Typography>
                <Box ml={2}>
                  <Chip
                    label={hipaaData?.compliance_level || 'unknown'}
                    color={hipaaData?.compliance_score && hipaaData.compliance_score >= 70 ? 'success' : 'error'}
                    size="small"
                  />
                </Box>
              </Box>
              <Typography variant="body2" color="text.secondary">
                风险级别: {hipaaData?.risk_level || 'unknown'}
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                合规状态概览
              </Typography>
              <Box display="flex" justifyContent="space-between" mb={1}>
                <Typography>合规要求</Typography>
                <Typography>5/7</Typography>
              </Box>
              <Box display="flex" justifyContent="space-between" mb={1}>
                <Typography>安全措施</Typography>
                <Typography>3/5</Typography>
              </Box>
              <Box display="flex" justifyContent="space-between">
                <Typography>违规项目</Typography>
                <Typography color="error">{hipaaData?.violations.length || 0}</Typography>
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
                      <TableCell>操作</TableCell>
                    </TableRow>
                  </TableHead>
                  <TableBody>
                    {hipaaData?.violations.map((violation, index) => (
                      <TableRow key={index}>
                        <TableCell>{violation.requirement_id}</TableCell>
                        <TableCell>{violation.title}</TableCell>
                        <TableCell>
                          <Chip
                            label={violation.severity}
                            color={violation.severity === 'high' ? 'error' : 'warning'}
                            size="small"
                          />
                        </TableCell>
                        <TableCell>{violation.description}</TableCell>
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

  const renderPrivacyProtection = () => (
    <Box>
      <Grid container spacing={3}>
        <Grid item xs={12} md={4}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                隐私风险评分
              </Typography>
              <Box display="flex" alignItems="center" mb={2}>
                <Typography variant="h3" color={getRiskColor(privacyData?.risk_level || 'unknown')}>
                  {privacyData?.risk_score || 0}
                </Typography>
                <Box ml={2}>
                  <Chip
                    label={privacyData?.risk_level || 'unknown'}
                    style={{ backgroundColor: getRiskColor(privacyData?.risk_level || 'unknown') }}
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
                保护措施评估
              </Typography>
              <Grid container spacing={2}>
                {Object.entries(privacyData?.protection_assessment || {}).map(([key, value]) => (
                  <Grid item xs={6} key={key}>
                    <Box display="flex" justifyContent="space-between" alignItems="center">
                      <Typography variant="body2" sx={{ textTransform: 'capitalize' }}>
                        {key.replace('_', ' ')}
                      </Typography>
                      <Box display="flex" alignItems="center">
                        <Typography variant="body2" mr={1}>
                          {value.score}%
                        </Typography>
                        <Chip
                          label={value.status}
                          color={value.status === 'adequate' ? 'success' : 'error'}
                          size="small"
                        />
                      </Box>
                    </Box>
                  </Grid>
                ))}
              </Grid>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                敏感数据检测
              </Typography>
              <TableContainer>
                <Table>
                  <TableHead>
                    <TableRow>
                      <TableCell>数据类型</TableCell>
                      <TableCell>内容</TableCell>
                      <TableCell>风险级别</TableCell>
                      <TableCell>保护要求</TableCell>
                    </TableRow>
                  </TableHead>
                  <TableBody>
                    {privacyData?.sensitive_data_found.map((data, index) => (
                      <TableRow key={index}>
                        <TableCell>{data.type}</TableCell>
                        <TableCell>
                          <Box display="flex" alignItems="center">
                            <Typography variant="body2" mr={1}>
                              {data.content}
                            </Typography>
                            <Tooltip title="查看详情">
                              <IconButton size="small">
                                <VisibilityIcon />
                              </IconButton>
                            </Tooltip>
                          </Box>
                        </TableCell>
                        <TableCell>
                          <Chip
                            label={data.risk_level}
                            style={{ backgroundColor: getRiskColor(data.risk_level) }}
                            size="small"
                          />
                        </TableCell>
                        <TableCell>{data.protection_required}</TableCell>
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

  const renderDataClassification = () => (
    <Box>
      <Grid container spacing={3}>
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                数据分类概览
              </Typography>
              <Box display="flex" alignItems="center" mb={2}>
                <Typography variant="h4" mr={2}>
                  {classificationData?.classification_results.length || 0}
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  个数据项已分类
                </Typography>
              </Box>
              <Typography variant="body2" color="text.secondary" mb={1}>
                总体敏感性级别: {classificationData?.overall_sensitivity_level || 'unknown'}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                分类置信度: {Math.round((classificationData?.classification_confidence || 0) * 100)}%
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                风险评估
              </Typography>
              <Box display="flex" alignItems="center" mb={2}>
                <Typography variant="h4" color={getRiskColor(classificationData?.risk_assessment.risk_level || 'unknown')}>
                  {classificationData?.risk_assessment.risk_score || 0}
                </Typography>
                <Box ml={2}>
                  <Chip
                    label={classificationData?.risk_assessment.risk_level || 'unknown'}
                    style={{ backgroundColor: getRiskColor(classificationData?.risk_assessment.risk_level || 'unknown') }}
                    size="small"
                  />
                </Box>
              </Box>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                分类结果详情
              </Typography>
              <TableContainer>
                <Table>
                  <TableHead>
                    <TableRow>
                      <TableCell>数据类别</TableCell>
                      <TableCell>内容</TableCell>
                      <TableCell>敏感性级别</TableCell>
                      <TableCell>访问控制</TableCell>
                      <TableCell>加密要求</TableCell>
                      <TableCell>审计要求</TableCell>
                    </TableRow>
                  </TableHead>
                  <TableBody>
                    {classificationData?.classification_results.map((result, index) => (
                      <TableRow key={index}>
                        <TableCell>{result.data_category}</TableCell>
                        <TableCell>{result.data_content}</TableCell>
                        <TableCell>
                          <Chip
                            label={result.sensitivity_level}
                            color={result.sensitivity_level === 'top_secret' ? 'error' : 'warning'}
                            size="small"
                          />
                        </TableCell>
                        <TableCell>
                          <Box>
                            {result.access_controls.map((control, idx) => (
                              <Chip
                                key={idx}
                                label={control}
                                size="small"
                                style={{ margin: '2px' }}
                              />
                            ))}
                          </Box>
                        </TableCell>
                        <TableCell>
                          {result.encryption_required ? (
                            <CheckCircle color="success" />
                          ) : (
                            <ErrorIcon color="error" />
                          )}
                        </TableCell>
                        <TableCell>
                          {result.audit_required ? (
                            <CheckCircle color="success" />
                          ) : (
                            <ErrorIcon color="error" />
                          )}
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
          { title: 'HIPAA合规建议', recommendations: hipaaData?.recommendations || [] },
          { title: '隐私保护建议', recommendations: privacyData?.recommendations || [] }
        ].map((section, index) => (
          <Grid item xs={12} md={6} key={index}>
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
          医疗合规分析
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
        <Tab label="HIPAA合规" icon={<SecurityIcon />} />
        <Tab label="隐私保护" icon={<SecurityIcon />} />
        <Tab label="数据分类" icon={<AssessmentIcon />} />
        <Tab label="建议措施" icon={<WarningIcon />} />
      </Tabs>

      {activeTab === 0 && renderHIPAACompliance()}
      {activeTab === 1 && renderPrivacyProtection()}
      {activeTab === 2 && renderDataClassification()}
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

export default HealthcareCompliance;
