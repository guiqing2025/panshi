import React, { useState, useEffect } from 'react';
import { useTheme } from '@mui/material/styles';
import {
  CheckCircle,
  Warning,
  Info
} from '@mui/icons-material';
import {
  Box,
  Paper,
  Typography,
  Card,
  CardContent,
  Grid,
  Chip,
  Button,
  Divider,
  Alert,
  CircularProgress,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  IconButton,
  Tooltip,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  List,
  ListItem,
  ListItemText,
  ListItemIcon,
  Accordion,
  AccordionSummary,
  AccordionDetails,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  TextField,
  Switch,
  FormControlLabel,
  Slider,
  LinearProgress,
  Stepper,
  Step,
  StepLabel,
  StepContent,
} from '@mui/material';
import {
  AddIcon,
  DownloadIcon,
  RefreshIcon,
  AssessmentIcon,
  SecurityIcon,
  ShieldIcon,
  ShareIcon,
  FilterListIcon,
  SearchIcon,
  SettingsIcon,
  WarningIcon,
  CheckCircleIcon,
  ErrorIcon,
  InfoIcon,
  TrendingUpIcon,
  TrendingDownIcon,
  ExpandMoreIcon,
} from '../../utils/iconImports';

interface RiskAssessmentProps {
  analysisId?: string;
  documentId?: string;
  userId?: string;
  onAssessmentComplete?: (result: any) => void;
}

interface RiskAssessment {
  id: string;
  analysis_id: string;
  risk_score: number;
  risk_level: 'low' | 'medium' | 'high' | 'critical';
  risk_factors: RiskFactor[];
  mitigation_strategies: MitigationStrategy[];
  compliance_status: 'compliant' | 'non_compliant' | 'partial_compliant' | 'pending';
  created_at: string;
}

interface RiskFactor {
  id: string;
  factor_name: string;
  factor_type: string;
  risk_score: number;
  impact_level: 'low' | 'medium' | 'high' | 'critical';
  likelihood: 'low' | 'medium' | 'high' | 'critical';
  description: string;
  evidence: string[];
  recommendations: string[];
}

interface MitigationStrategy {
  id: string;
  strategy_name: string;
  strategy_type: string;
  effectiveness: number;
  cost_level: 'low' | 'medium' | 'high';
  implementation_time: string;
  description: string;
  steps: string[];
  resources_required: string[];
}

const RiskAssessment: React.FC<RiskAssessmentProps> = ({
  analysisId,
  documentId,
  userId = 'test-user-id',
  onAssessmentComplete,
}) => {
  const theme = useTheme();
  const [loading, setLoading] = useState(false);
  const [assessment, setAssessment] = useState<RiskAssessment | null>(null);
  const [riskFactors, setRiskFactors] = useState<RiskFactor[]>([]);
  const [mitigationStrategies, setMitigationStrategies] = useState<MitigationStrategy[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [showFactorDialog, setShowFactorDialog] = useState(false);
  const [showStrategyDialog, setShowStrategyDialog] = useState(false);
  const [selectedFactor, setSelectedFactor] = useState<RiskFactor | null>(null);
  const [selectedStrategy, setSelectedStrategy] = useState<MitigationStrategy | null>(null);

  // 执行风险评估
  const performRiskAssessment = async () => {
    if (!analysisId) {
      setError('请先选择分析结果');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const response = await fetch('/api/v1/compliance/risk-assessment', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('token')}`,
        },
        body: JSON.stringify({
          analysis_id: analysisId,
          user_id: userId,
        }),
      });

      if (response.ok) {
        const result = await response.json();
        setAssessment(result.assessment);
        setRiskFactors(result.risk_factors || []);
        setMitigationStrategies(result.mitigation_strategies || []);
        onAssessmentComplete?.(result);
      } else {
        const errorData = await response.json();
        setError(errorData.detail || '风险评估失败');
      }
    } catch (err) {
      setError('网络错误，请稍后重试');
      console.error('风险评估失败:', err);
    } finally {
      setLoading(false);
    }
  };

  // 获取风险因素
  const fetchRiskFactors = async () => {
    try {
      const response = await fetch(`/api/v1/compliance/risk-factors?analysis_id=${analysisId}`);
      if (response.ok) {
        const data = await response.json();
        setRiskFactors(data.risk_factors || []);
      }
    } catch (err) {
      console.error('获取风险因素失败:', err);
    }
  };

  // 获取缓解策略
  const fetchMitigationStrategies = async () => {
    try {
      const response = await fetch(`/api/v1/compliance/mitigation-strategies?analysis_id=${analysisId}`);
      if (response.ok) {
        const data = await response.json();
        setMitigationStrategies(data.strategies || []);
      }
    } catch (err) {
      console.error('获取缓解策略失败:', err);
    }
  };

  useEffect(() => {
    if (analysisId) {
      fetchRiskFactors();
      fetchMitigationStrategies();
    }
  }, [analysisId]);

  const getRiskLevelColor = (level: string) => {
    switch (level) {
      case 'low':
        return theme.palette.success.main;
      case 'medium':
        return theme.palette.warning.main;
      case 'high':
        return theme.palette.error.main;
      case 'critical':
        return theme.palette.error.dark;
      default:
        return theme.palette.grey[500];
    }
  };

  const getRiskLevelIcon = (level: string) => {
    switch (level) {
      case 'low':
        return <CheckCircle color="success" />;
      case 'medium':
        return <Warning color="warning" />;
      case 'high':
        return <ErrorIcon color="error" />;
      case 'critical':
        return <ErrorIcon color="error" />;
      default:
        return <Info color="info" />;
    }
  };

  const getComplianceStatusColor = (status: string) => {
    switch (status) {
      case 'compliant':
        return theme.palette.success.main;
      case 'partial_compliant':
        return theme.palette.warning.main;
      case 'non_compliant':
        return theme.palette.error.main;
      case 'pending':
        return theme.palette.info.main;
      default:
        return theme.palette.grey[500];
    }
  };

  const getComplianceStatusIcon = (status: string) => {
    switch (status) {
      case 'compliant':
        return <CheckCircle color="success" />;
      case 'partial_compliant':
        return <Warning color="warning" />;
      case 'non_compliant':
        return <ErrorIcon color="error" />;
      case 'pending':
        return <Info color="info" />;
      default:
        return <Info color="info" />;
    }
  };

  const renderRiskOverview = () => (
    <Grid container spacing={3}>
      <Grid item xs={12} md={6}>
        <Card>
          <CardContent>
            <Typography variant="h6" gutterBottom>
              风险概览
            </Typography>
            {assessment ? (
              <Box>
                <Box display="flex" alignItems="center" mb={2}>
                  <Typography variant="body1" mr={1}>
                    风险评分:
                  </Typography>
                  <Chip
                    label={`${assessment.risk_score}/100`}
                    color={assessment.risk_score > 70 ? 'error' : assessment.risk_score > 40 ? 'warning' : 'success'}
                    icon={getRiskLevelIcon(assessment.risk_level)}
                  />
                </Box>
                <Box display="flex" alignItems="center" mb={2}>
                  <Typography variant="body1" mr={1}>
                    风险等级:
                  </Typography>
                  <Chip
                    label={assessment.risk_level}
                    style={{ backgroundColor: getRiskLevelColor(assessment.risk_level) }}
                    icon={getRiskLevelIcon(assessment.risk_level)}
                  />
                </Box>
                <Box display="flex" alignItems="center" mb={2}>
                  <Typography variant="body1" mr={1}>
                    合规状态:
                  </Typography>
                  <Chip
                    label={assessment.compliance_status}
                    style={{ backgroundColor: getComplianceStatusColor(assessment.compliance_status) }}
                    icon={getComplianceStatusIcon(assessment.compliance_status)}
                  />
                </Box>
                <LinearProgress
                  variant="determinate"
                  value={assessment.risk_score}
                  color={assessment.risk_score > 70 ? 'error' : assessment.risk_score > 40 ? 'warning' : 'success'}
                  sx={{ mt: 2 }}
                />
              </Box>
            ) : (
              <Typography color="textSecondary">
                请先执行风险评估
              </Typography>
            )}
          </CardContent>
        </Card>
      </Grid>
      
      <Grid item xs={12} md={6}>
        <Card>
          <CardContent>
            <Typography variant="h6" gutterBottom>
              风险因素统计
            </Typography>
            {riskFactors.length > 0 ? (
              <Box>
                <Box display="flex" justifyContent="space-between" mb={1}>
                  <Typography variant="body2">高风险因素</Typography>
                  <Typography variant="body2">
                    {riskFactors.filter(f => f.impact_level === 'high' || f.impact_level === 'critical').length}
                  </Typography>
                </Box>
                <Box display="flex" justifyContent="space-between" mb={1}>
                  <Typography variant="body2">中风险因素</Typography>
                  <Typography variant="body2">
                    {riskFactors.filter(f => f.impact_level === 'medium').length}
                  </Typography>
                </Box>
                <Box display="flex" justifyContent="space-between" mb={1}>
                  <Typography variant="body2">低风险因素</Typography>
                  <Typography variant="body2">
                    {riskFactors.filter(f => f.impact_level === 'low').length}
                  </Typography>
                </Box>
                <Divider sx={{ my: 2 }} />
                <Typography variant="body2" color="textSecondary">
                  总计 {riskFactors.length} 个风险因素
                </Typography>
              </Box>
            ) : (
              <Typography color="textSecondary">
                未识别到风险因素
              </Typography>
            )}
          </CardContent>
        </Card>
      </Grid>
    </Grid>
  );

  const renderRiskFactors = () => (
    <Box>
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={2}>
        <Typography variant="h6">
          风险因素 ({riskFactors.length})
        </Typography>
        <Button
          variant="outlined"
          startIcon={<AddIcon />}
          onClick={() => setShowFactorDialog(true)}
        >
          添加风险因素
        </Button>
      </Box>
      
      {riskFactors.length > 0 ? (
        <List>
          {riskFactors.map((factor, index) => (
            <Accordion key={index}>
              <AccordionSummary expandIcon={<ExpandMoreIcon />}>
                <Box display="flex" alignItems="center" width="100%">
                  <Box mr={2}>
                    {getRiskLevelIcon(factor.impact_level)}
                  </Box>
                  <Box flexGrow={1}>
                    <Typography variant="subtitle1">
                      {factor.factor_name}
                    </Typography>
                    <Typography variant="body2" color="textSecondary">
                      {factor.factor_type} • 风险评分: {factor.risk_score}/100
                    </Typography>
                  </Box>
                  <Box display="flex" gap={1}>
                    <Chip
                      label={factor.impact_level}
                      size="small"
                      style={{ backgroundColor: getRiskLevelColor(factor.impact_level) }}
                    />
                    <Chip
                      label={factor.likelihood}
                      size="small"
                      color="info"
                    />
                  </Box>
                </Box>
              </AccordionSummary>
              <AccordionDetails>
                <Box>
                  <Typography variant="body2" gutterBottom>
                    <strong>描述:</strong> {factor.description}
                  </Typography>
                  {factor.evidence && factor.evidence.length > 0 && (
                    <Box mt={2}>
                      <Typography variant="subtitle2" gutterBottom>
                        证据:
                      </Typography>
                      <List dense>
                        {factor.evidence.map((evidence, idx) => (
                          <ListItem key={idx}>
                            <ListItemIcon>
                              <Info color="info" />
                            </ListItemIcon>
                            <ListItemText primary={evidence} />
                          </ListItem>
                        ))}
                      </List>
                    </Box>
                  )}
                  {factor.recommendations && factor.recommendations.length > 0 && (
                    <Box mt={2}>
                      <Typography variant="subtitle2" gutterBottom>
                        建议:
                      </Typography>
                      <List dense>
                        {factor.recommendations.map((rec, idx) => (
                          <ListItem key={idx}>
                            <ListItemIcon>
                              <CheckCircle color="success" />
                            </ListItemIcon>
                            <ListItemText primary={rec} />
                          </ListItem>
                        ))}
                      </List>
                    </Box>
                  )}
                </Box>
              </AccordionDetails>
            </Accordion>
          ))}
        </List>
      ) : (
        <Box textAlign="center" py={4}>
          <Typography color="textSecondary">
            暂无风险因素
          </Typography>
        </Box>
      )}
    </Box>
  );

  const renderMitigationStrategies = () => (
    <Box>
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={2}>
        <Typography variant="h6">
          缓解策略 ({mitigationStrategies.length})
        </Typography>
        <Button
          variant="outlined"
          startIcon={<AddIcon />}
          onClick={() => setShowStrategyDialog(true)}
        >
          添加缓解策略
        </Button>
      </Box>
      
      {mitigationStrategies.length > 0 ? (
        <Grid container spacing={2}>
          {mitigationStrategies.map((strategy, index) => (
            <Grid item xs={12} md={6} key={index}>
              <Card>
                <CardContent>
                  <Box display="flex" justifyContent="space-between" alignItems="flex-start" mb={1}>
                    <Typography variant="h6">
                      {strategy.strategy_name}
                    </Typography>
                    <Chip
                      label={strategy.cost_level}
                      size="small"
                      color={strategy.cost_level === 'low' ? 'success' : strategy.cost_level === 'medium' ? 'warning' : 'error'}
                    />
                  </Box>
                  <Typography variant="body2" color="textSecondary" mb={2}>
                    {strategy.strategy_type}
                  </Typography>
                  <Typography variant="body2" mb={2}>
                    {strategy.description}
                  </Typography>
                  <Box display="flex" justifyContent="space-between" alignItems="center" mb={2}>
                    <Typography variant="body2">
                      有效性: {strategy.effectiveness}%
                    </Typography>
                    <Typography variant="body2">
                      实施时间: {strategy.implementation_time}
                    </Typography>
                  </Box>
                  <LinearProgress
                    variant="determinate"
                    value={strategy.effectiveness}
                    color={strategy.effectiveness > 70 ? 'success' : strategy.effectiveness > 40 ? 'warning' : 'error'}
                  />
                </CardContent>
              </Card>
            </Grid>
          ))}
        </Grid>
      ) : (
        <Box textAlign="center" py={4}>
          <Typography color="textSecondary">
            暂无缓解策略
          </Typography>
        </Box>
      )}
    </Box>
  );

  const renderRiskFactorDialog = () => (
    <Dialog
      open={showFactorDialog}
      onClose={() => setShowFactorDialog(false)}
      maxWidth="md"
      fullWidth
    >
      <DialogTitle>
        {selectedFactor ? '风险因素详情' : '添加风险因素'}
      </DialogTitle>
      <DialogContent>
        {selectedFactor && (
          <Box>
            <Typography variant="h6" gutterBottom>
              {selectedFactor.factor_name}
            </Typography>
            <Typography variant="body2" color="textSecondary" gutterBottom>
              类型: {selectedFactor.factor_type}
            </Typography>
            <Typography variant="body2" gutterBottom>
              {selectedFactor.description}
            </Typography>
            <Box display="flex" gap={2} mt={2}>
              <Chip
                label={`影响: ${selectedFactor.impact_level}`}
                style={{ backgroundColor: getRiskLevelColor(selectedFactor.impact_level) }}
              />
              <Chip
                label={`可能性: ${selectedFactor.likelihood}`}
                color="info"
              />
              <Chip
                label={`评分: ${selectedFactor.risk_score}/100`}
                color="primary"
              />
            </Box>
          </Box>
        )}
      </DialogContent>
      <DialogActions>
        <Button onClick={() => setShowFactorDialog(false)}>
          关闭
        </Button>
      </DialogActions>
    </Dialog>
  );

  const renderStrategyDialog = () => (
    <Dialog
      open={showStrategyDialog}
      onClose={() => setShowStrategyDialog(false)}
      maxWidth="md"
      fullWidth
    >
      <DialogTitle>
        {selectedStrategy ? '缓解策略详情' : '添加缓解策略'}
      </DialogTitle>
      <DialogContent>
        {selectedStrategy && (
          <Box>
            <Typography variant="h6" gutterBottom>
              {selectedStrategy.strategy_name}
            </Typography>
            <Typography variant="body2" color="textSecondary" gutterBottom>
              类型: {selectedStrategy.strategy_type}
            </Typography>
            <Typography variant="body2" gutterBottom>
              {selectedStrategy.description}
            </Typography>
            <Box display="flex" gap={2} mt={2}>
              <Chip
                label={`有效性: ${selectedStrategy.effectiveness}%`}
                color="success"
              />
              <Chip
                label={`成本: ${selectedStrategy.cost_level}`}
                color="warning"
              />
              <Chip
                label={`时间: ${selectedStrategy.implementation_time}`}
                color="info"
              />
            </Box>
          </Box>
        )}
      </DialogContent>
      <DialogActions>
        <Button onClick={() => setShowStrategyDialog(false)}>
          关闭
        </Button>
      </DialogActions>
    </Dialog>
  );

  return (
    <Box sx={{ p: 3 }}>
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={3}>
        <Typography variant="h4" component="h1">
          风险评估
        </Typography>
        <Box>
          <Button
            variant="contained"
            startIcon={<AssessmentIcon />}
            onClick={performRiskAssessment}
            disabled={loading || !analysisId}
            sx={{ mr: 1 }}
          >
            {loading ? <CircularProgress size={20} /> : '执行评估'}
          </Button>
          <Button
            variant="outlined"
            startIcon={<RefreshIcon />}
            onClick={() => {
              setAssessment(null);
              setRiskFactors([]);
              setMitigationStrategies([]);
              setError(null);
            }}
          >
            重置
          </Button>
        </Box>
      </Box>

      {error && (
        <Alert severity="error" sx={{ mb: 3 }}>
          {error}
        </Alert>
      )}

      <Box sx={{ mb: 3 }}>
        {renderRiskOverview()}
      </Box>

      <Box sx={{ mb: 3 }}>
        {renderRiskFactors()}
      </Box>

      <Box>
        {renderMitigationStrategies()}
      </Box>

      {renderRiskFactorDialog()}
      {renderStrategyDialog()}
    </Box>
  );
};

export default RiskAssessment;
