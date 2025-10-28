import React, { useState, useEffect } from 'react';
import { useTheme } from '@mui/material/styles';
import {
  CheckCircle,
  Warning,
  Info,
  Person,
  CreditCard,
  Phone,
  Email,
  LocalHospital,
  Business,
  Public,
  AccountBalance,
  Security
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
} from '@mui/material';
import {
  AddIcon,
  DownloadIcon,
  RefreshIcon,
  AssessmentIcon,
  SecurityIcon,
  VisibilityIcon,
  VisibilityOffIcon,
  ShareIcon,
  FilterListIcon,
  SearchIcon,
  SettingsIcon,
  WarningIcon,
  CheckCircleIcon,
  ErrorIcon,
  InfoIcon,
  ExpandMoreIcon,
} from '../../utils/iconImports';

interface SensitiveDataDetectionProps {
  analysisId?: string;
  documentId?: string;
  userId?: string;
  onDetectionComplete?: (result: any) => void;
}

interface SensitiveDataDetection {
  id: string;
  analysis_id: string;
  data_type: string;
  field_name: string;
  field_value: string;
  confidence_score: number;
  risk_level: 'low' | 'medium' | 'high' | 'critical';
  context: string;
  start_position: number;
  end_position: number;
  created_at: string;
}

interface DetectionRule {
  id: string;
  rule_name: string;
  data_type: string;
  pattern: string;
  risk_level: 'low' | 'medium' | 'high' | 'critical';
  description: string;
  is_active: boolean;
  industry_type: string;
}

const SensitiveDataDetection: React.FC<SensitiveDataDetectionProps> = ({
  analysisId,
  documentId,
  userId = 'test-user-id',
  onDetectionComplete,
}) => {
  const theme = useTheme();
  const [loading, setLoading] = useState(false);
  const [detections, setDetections] = useState<SensitiveDataDetection[]>([]);
  const [rules, setRules] = useState<DetectionRule[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [showRuleDialog, setShowRuleDialog] = useState(false);
  const [selectedRule, setSelectedRule] = useState<DetectionRule | null>(null);
  const [filterType, setFilterType] = useState<string>('all');
  const [filterRiskLevel, setFilterRiskLevel] = useState<string>('all');
  const [searchTerm, setSearchTerm] = useState<string>('');

  // 执行敏感信息检测
  const performSensitiveDataDetection = async () => {
    if (!analysisId) {
      setError('请先选择分析结果');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const response = await fetch('/api/v1/compliance/sensitive-data-detection', {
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
        setDetections(result.detections || []);
        onDetectionComplete?.(result);
      } else {
        const errorData = await response.json();
        setError(errorData.detail || '敏感信息检测失败');
      }
    } catch (err) {
      setError('网络错误，请稍后重试');
      console.error('敏感信息检测失败:', err);
    } finally {
      setLoading(false);
    }
  };

  // 获取检测规则
  const fetchDetectionRules = async () => {
    try {
      const response = await fetch('/api/v1/compliance/detection-rules');
      if (response.ok) {
        const data = await response.json();
        setRules(data.rules || []);
      }
    } catch (err) {
      console.error('获取检测规则失败:', err);
    }
  };

  // 获取敏感信息检测结果
  const fetchDetections = async () => {
    try {
      const response = await fetch(`/api/v1/compliance/sensitive-data-detection?analysis_id=${analysisId}`);
      if (response.ok) {
        const data = await response.json();
        setDetections(data.detections || []);
      }
    } catch (err) {
      console.error('获取检测结果失败:', err);
    }
  };

  useEffect(() => {
    fetchDetectionRules();
    if (analysisId) {
      fetchDetections();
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

  const getDataTypeIcon = (dataType: string) => {
    switch (dataType.toLowerCase()) {
      case 'personal_id':
      case 'social_security':
        return <Person color="primary" />;
      case 'credit_card':
      case 'bank_account':
        return <CreditCard color="error" />;
      case 'phone_number':
        return <Phone color="info" />;
      case 'email':
        return <Email color="success" />;
      case 'medical_record':
        return <LocalHospital color="warning" />;
      case 'driver_license':
        return <Business color="info" />;
      case 'passport':
        return <Public color="primary" />;
      case 'financial_data':
        return <AccountBalance color="error" />;
      default:
        return <Security color="inherit" />;
    }
  };

  const getDataTypeColor = (dataType: string) => {
    switch (dataType.toLowerCase()) {
      case 'personal_id':
      case 'social_security':
        return theme.palette.primary.main;
      case 'credit_card':
      case 'bank_account':
        return theme.palette.error.main;
      case 'phone_number':
        return theme.palette.info.main;
      case 'email':
        return theme.palette.success.main;
      case 'medical_record':
        return theme.palette.warning.main;
      case 'driver_license':
        return theme.palette.info.main;
      case 'passport':
        return theme.palette.primary.main;
      case 'financial_data':
        return theme.palette.error.main;
      default:
        return theme.palette.grey[500];
    }
  };

  const getDataTypeLabel = (dataType: string) => {
    const labels: { [key: string]: string } = {
      'personal_id': '个人身份信息',
      'phone_number': '手机号码',
      'email': '邮箱地址',
      'bank_account': '银行账户',
      'credit_card': '信用卡号',
      'social_security': '社会保障号',
      'passport': '护照号码',
      'driver_license': '驾驶证号',
      'medical_record': '医疗记录',
      'financial_data': '财务数据',
    };
    return labels[dataType] || dataType;
  };

  const filteredDetections = detections.filter(detection => {
    const matchesType = filterType === 'all' || detection.data_type === filterType;
    const matchesRiskLevel = filterRiskLevel === 'all' || detection.risk_level === filterRiskLevel;
    const matchesSearch = searchTerm === '' || 
      detection.field_name.toLowerCase().includes(searchTerm.toLowerCase()) ||
      detection.field_value.toLowerCase().includes(searchTerm.toLowerCase()) ||
      detection.context.toLowerCase().includes(searchTerm.toLowerCase());
    
    return matchesType && matchesRiskLevel && matchesSearch;
  });

  const renderDetectionOverview = () => (
    <Grid container spacing={3}>
      <Grid item xs={12} md={6}>
        <Card>
          <CardContent>
            <Typography variant="h6" gutterBottom>
              检测概览
            </Typography>
            <Box display="flex" justifyContent="space-between" mb={1}>
              <Typography variant="body2">总检测数</Typography>
              <Typography variant="body2">{detections.length}</Typography>
            </Box>
            <Box display="flex" justifyContent="space-between" mb={1}>
              <Typography variant="body2">高风险</Typography>
              <Typography variant="body2">
                {detections.filter(d => d.risk_level === 'high' || d.risk_level === 'critical').length}
              </Typography>
            </Box>
            <Box display="flex" justifyContent="space-between" mb={1}>
              <Typography variant="body2">中风险</Typography>
              <Typography variant="body2">
                {detections.filter(d => d.risk_level === 'medium').length}
              </Typography>
            </Box>
            <Box display="flex" justifyContent="space-between" mb={1}>
              <Typography variant="body2">低风险</Typography>
              <Typography variant="body2">
                {detections.filter(d => d.risk_level === 'low').length}
              </Typography>
            </Box>
          </CardContent>
        </Card>
      </Grid>
      
      <Grid item xs={12} md={6}>
        <Card>
          <CardContent>
            <Typography variant="h6" gutterBottom>
              数据类型分布
            </Typography>
            {Object.entries(
              detections.reduce((acc, detection) => {
                acc[detection.data_type] = (acc[detection.data_type] || 0) + 1;
                return acc;
              }, {} as { [key: string]: number })
            ).map(([type, count]) => (
              <Box key={type} display="flex" justifyContent="space-between" mb={1}>
                <Typography variant="body2">{getDataTypeLabel(type)}</Typography>
                <Typography variant="body2">{count}</Typography>
              </Box>
            ))}
          </CardContent>
        </Card>
      </Grid>
    </Grid>
  );

  const renderDetectionRules = () => (
    <Box>
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={2}>
        <Typography variant="h6">
          检测规则 ({rules.length})
        </Typography>
        <Button
          variant="outlined"
          startIcon={<AddIcon />}
          onClick={() => setShowRuleDialog(true)}
        >
          添加规则
        </Button>
      </Box>
      
      <Grid container spacing={2}>
        {rules.map((rule) => (
          <Grid item xs={12} md={6} lg={4} key={rule.id}>
            <Card
              sx={{ cursor: 'pointer', '&:hover': { boxShadow: 3 } }}
              onClick={() => {
                setSelectedRule(rule);
                setShowRuleDialog(true);
              }}
            >
              <CardContent>
                <Box display="flex" alignItems="center" mb={1}>
                  {getDataTypeIcon(rule.data_type)}
                  <Typography variant="h6" sx={{ ml: 1 }}>
                    {rule.rule_name}
                  </Typography>
                </Box>
                <Typography variant="body2" color="textSecondary" mb={1}>
                  {rule.data_type} • {rule.industry_type}
                </Typography>
                <Typography variant="body2" noWrap mb={1}>
                  {rule.description}
                </Typography>
                <Box display="flex" justifyContent="space-between" alignItems="center">
                  <Chip
                    label={rule.risk_level}
                    size="small"
                    style={{ backgroundColor: getRiskLevelColor(rule.risk_level) }}
                  />
                  <Chip
                    label={rule.is_active ? '启用' : '禁用'}
                    size="small"
                    color={rule.is_active ? 'success' : 'default'}
                  />
                </Box>
              </CardContent>
            </Card>
          </Grid>
        ))}
      </Grid>
    </Box>
  );

  const renderDetections = () => (
    <Box>
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={2}>
        <Typography variant="h6">
          检测结果 ({filteredDetections.length})
        </Typography>
        <Box display="flex" gap={1}>
          <TextField
            size="small"
            placeholder="搜索..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            sx={{ width: 200 }}
          />
          <FormControl size="small" sx={{ minWidth: 120 }}>
            <InputLabel>数据类型</InputLabel>
            <Select
              value={filterType}
              onChange={(e) => setFilterType(e.target.value)}
            >
              <MenuItem value="all">全部</MenuItem>
              {Array.from(new Set(detections.map(d => d.data_type))).map(type => (
                <MenuItem key={type} value={type}>
                  {getDataTypeLabel(type)}
                </MenuItem>
              ))}
            </Select>
          </FormControl>
          <FormControl size="small" sx={{ minWidth: 120 }}>
            <InputLabel>风险等级</InputLabel>
            <Select
              value={filterRiskLevel}
              onChange={(e) => setFilterRiskLevel(e.target.value)}
            >
              <MenuItem value="all">全部</MenuItem>
              <MenuItem value="low">低风险</MenuItem>
              <MenuItem value="medium">中风险</MenuItem>
              <MenuItem value="high">高风险</MenuItem>
              <MenuItem value="critical">严重风险</MenuItem>
            </Select>
          </FormControl>
        </Box>
      </Box>
      
      {filteredDetections.length > 0 ? (
        <List>
          {filteredDetections.map((detection, index) => (
            <Accordion key={index}>
              <AccordionSummary expandIcon={<ExpandMoreIcon />}>
                <Box display="flex" alignItems="center" width="100%">
                  <Box mr={2}>
                    {getDataTypeIcon(detection.data_type)}
                  </Box>
                  <Box flexGrow={1}>
                    <Typography variant="subtitle1">
                      {getDataTypeLabel(detection.data_type)}
                    </Typography>
                    <Typography variant="body2" color="textSecondary">
                      {detection.field_name || 'N/A'} • 置信度: {detection.confidence_score ? (detection.confidence_score * 100).toFixed(1) : '0.0'}%
                    </Typography>
                  </Box>
                  <Box display="flex" gap={1}>
                    <Chip
                      label={detection.risk_level}
                      size="small"
                      style={{ backgroundColor: getRiskLevelColor(detection.risk_level) }}
                    />
                    <Chip
                      label={`${detection.confidence_score ? (detection.confidence_score * 100).toFixed(1) : '0.0'}%`}
                      size="small"
                      color="info"
                    />
                  </Box>
                </Box>
              </AccordionSummary>
              <AccordionDetails>
                <Box>
                  <Typography variant="body2" gutterBottom>
                    <strong>字段名:</strong> {detection.field_name || 'N/A'}
                  </Typography>
                  <Typography variant="body2" gutterBottom>
                    <strong>字段值:</strong> {detection.field_value || 'N/A'}
                  </Typography>
                  <Typography variant="body2" gutterBottom>
                    <strong>上下文:</strong> {detection.context || 'N/A'}
                  </Typography>
                  <Typography variant="body2" gutterBottom>
                    <strong>位置:</strong> {detection.start_position}-{detection.end_position}
                  </Typography>
                  <Box display="flex" alignItems="center" mt={2}>
                    <Typography variant="body2" mr={1}>
                      置信度:
                    </Typography>
                    <LinearProgress
                      variant="determinate"
                      value={detection.confidence_score * 100}
                      color={detection.confidence_score > 0.8 ? 'success' : detection.confidence_score > 0.6 ? 'warning' : 'error'}
                      sx={{ flexGrow: 1, mr: 1 }}
                    />
                    <Typography variant="body2">
                      {detection.confidence_score ? (detection.confidence_score * 100).toFixed(1) : '0.0'}%
                    </Typography>
                  </Box>
                </Box>
              </AccordionDetails>
            </Accordion>
          ))}
        </List>
      ) : (
        <Box textAlign="center" py={4}>
          <Typography color="textSecondary">
            未检测到敏感信息
          </Typography>
        </Box>
      )}
    </Box>
  );

  const renderRuleDialog = () => (
    <Dialog
      open={showRuleDialog}
      onClose={() => setShowRuleDialog(false)}
      maxWidth="md"
      fullWidth
    >
      <DialogTitle>
        {selectedRule ? '检测规则详情' : '添加检测规则'}
      </DialogTitle>
      <DialogContent>
        {selectedRule && (
          <Box>
            <Typography variant="h6" gutterBottom>
              {selectedRule.rule_name}
            </Typography>
            <Typography variant="body2" color="textSecondary" gutterBottom>
              类型: {selectedRule.data_type} | 行业: {selectedRule.industry_type}
            </Typography>
            <Typography variant="body2" gutterBottom>
              {selectedRule.description}
            </Typography>
            <Typography variant="body2" gutterBottom>
              <strong>检测模式:</strong> {selectedRule.pattern}
            </Typography>
            <Box display="flex" alignItems="center" mt={2}>
              <Typography variant="body2" mr={1}>
                风险等级:
              </Typography>
              <Chip
                label={selectedRule.risk_level}
                style={{ backgroundColor: getRiskLevelColor(selectedRule.risk_level) }}
              />
            </Box>
          </Box>
        )}
      </DialogContent>
      <DialogActions>
        <Button onClick={() => setShowRuleDialog(false)}>
          关闭
        </Button>
      </DialogActions>
    </Dialog>
  );

  return (
    <Box sx={{ p: 3 }}>
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={3}>
        <Typography variant="h4" component="h1">
          敏感信息检测
        </Typography>
        <Box>
          <Button
            variant="contained"
            startIcon={<AssessmentIcon />}
            onClick={performSensitiveDataDetection}
            disabled={loading || !analysisId}
            sx={{ mr: 1 }}
          >
            {loading ? <CircularProgress size={20} /> : '执行检测'}
          </Button>
          <Button
            variant="outlined"
            startIcon={<RefreshIcon />}
            onClick={() => {
              setDetections([]);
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
        {renderDetectionOverview()}
      </Box>

      <Box sx={{ mb: 3 }}>
        {renderDetectionRules()}
      </Box>

      <Box>
        {renderDetections()}
      </Box>

      {renderRuleDialog()}
    </Box>
  );
};

export default SensitiveDataDetection;
