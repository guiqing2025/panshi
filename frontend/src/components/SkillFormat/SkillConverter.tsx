import React, { useState } from 'react';
import {
  Box,
  Card,
  CardContent,
  Typography,
  TextField,
  Button,
  Select,
  MenuItem,
  FormControl,
  InputLabel,
  Switch,
  FormControlLabel,
  Alert,
  CircularProgress,
  Chip,
  Divider,
  Accordion,
  AccordionSummary,
  AccordionDetails,
  List,
  ListItem,
  ListItemText,
  ListItemIcon,
  Paper,
  Stepper,
  Step,
  StepLabel,
} from '@mui/material';
import {
  ExpandMore as ExpandMoreIcon,
  Transform as TransformIcon,
  CheckCircle as CheckCircleIcon,
  Error as ErrorIcon,
  Info as InfoIcon,
  AutoAwesome as AutoAwesomeIcon,
  Timeline as TimelineIcon,
  Build as BuildIcon,
  TrendingUp as TrendingUpIcon,
  List as ListIcon,
} from '@mui/icons-material';
import { styled } from '@mui/material/styles';
import SkillDisplay from './SkillDisplay';

// 类型定义
interface SkillType {
  value: string;
  label: string;
  description: string;
}

interface SkillConverterProps {
  onConvert?: (skillOutput: any) => void;
  initialContent?: string;
}

// 样式组件
const ConverterCard = styled(Card)(({ theme }) => ({
  marginBottom: theme.spacing(2),
  borderRadius: theme.spacing(2),
  boxShadow: theme.shadows[4],
}));

const ConverterHeader = styled(Box)(({ theme }) => ({
  background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
  color: 'white',
  padding: theme.spacing(3),
  borderRadius: `${theme.spacing(2)} ${theme.spacing(2)} 0 0`,
}));

const SkillConverter: React.FC<SkillConverterProps> = ({
  onConvert,
  initialContent = '',
}) => {
  const [content, setContent] = useState(initialContent);
  const [skillType, setSkillType] = useState('analysis');
  const [includeTools, setIncludeTools] = useState(true);
  const [includeMetrics, setIncludeMetrics] = useState(true);
  const [includeChecklist, setIncludeChecklist] = useState(true);
  const [isConverting, setIsConverting] = useState(false);
  const [conversionResult, setConversionResult] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);
  const [analysisResult, setAnalysisResult] = useState<any>(null);

  const skillTypes: SkillType[] = [
    { value: 'analysis', label: '分析类', description: '数据分析和评估技能' },
    { value: 'assessment', label: '评估类', description: '风险评估和检查技能' },
    { value: 'recommendation', label: '建议类', description: '方案推荐和指导技能' },
    { value: 'implementation', label: '实施类', description: '具体实施和执行技能' },
    { value: 'monitoring', label: '监控类', description: '监控和跟踪技能' },
    { value: 'reporting', label: '报告类', description: '报告生成和总结技能' },
  ];

  const handleConvert = async () => {
    if (!content.trim()) {
      setError('请输入要转换的内容');
      return;
    }

    setIsConverting(true);
    setError(null);
    setConversionResult(null);

    try {
      const response = await fetch('/api/v1/skill-format/convert-chat-response', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('auth_token')}`,
        },
        body: JSON.stringify({
          chat_response: content,
          skill_type: skillType,
        }),
      });

      const result = await response.json();

      if (result.status === 'success') {
        setConversionResult(result.skill_output);
        if (onConvert) {
          onConvert(result.skill_output);
        }
      } else {
        setError(result.message || '转换失败');
      }
    } catch (err) {
      setError('网络错误，请稍后重试');
    } finally {
      setIsConverting(false);
    }
  };

  const handleAnalyze = async () => {
    if (!content.trim()) {
      setError('请输入要分析的内容');
      return;
    }

    try {
      const response = await fetch('/api/v1/skill-format/analyze-content', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('auth_token')}`,
        },
        body: JSON.stringify({
          content: content,
        }),
      });

      const result = await response.json();

      if (result.status === 'success') {
        setAnalysisResult(result);
      } else {
        setError(result.message || '分析失败');
      }
    } catch (err) {
      setError('网络错误，请稍后重试');
    }
  };

  const handleClear = () => {
    setContent('');
    setConversionResult(null);
    setAnalysisResult(null);
    setError(null);
  };

  return (
    <Box>
      {/* 转换器头部 */}
      <ConverterCard>
        <ConverterHeader>
          <Box display="flex" alignItems="center" gap={2}>
            <TransformIcon sx={{ fontSize: 32 }} />
            <Box>
              <Typography variant="h4" gutterBottom>
                Skill格式转换器
              </Typography>
              <Typography variant="subtitle1" sx={{ opacity: 0.9 }}>
                将数据合规分析助手的输出转换为结构化的Skill格式
              </Typography>
            </Box>
          </Box>
        </ConverterHeader>

        <CardContent>
          {/* 内容输入 */}
          <Box mb={3}>
            <Typography variant="h6" gutterBottom>
              输入内容
            </Typography>
            <TextField
              multiline
              rows={8}
              fullWidth
              value={content}
              onChange={(e) => setContent(e.target.value)}
              placeholder="请输入要转换的内容，例如：数据合规分析报告、实施步骤、操作指南等..."
              variant="outlined"
            />
          </Box>

          {/* 转换选项 */}
          <Box mb={3}>
            <Typography variant="h6" gutterBottom>
              转换选项
            </Typography>
            <Box display="flex" flexWrap="wrap" gap={2} mb={2}>
              <FormControl sx={{ minWidth: 200 }}>
                <InputLabel>技能类型</InputLabel>
                <Select
                  value={skillType}
                  onChange={(e) => setSkillType(e.target.value)}
                  label="技能类型"
                >
                  {skillTypes.map((type) => (
                    <MenuItem key={type.value} value={type.value}>
                      <Box>
                        <Typography variant="body1">{type.label}</Typography>
                        <Typography variant="caption" color="text.secondary">
                          {type.description}
                        </Typography>
                      </Box>
                    </MenuItem>
                  ))}
                </Select>
              </FormControl>
            </Box>
            <Box display="flex" flexWrap="wrap" gap={2}>
              <FormControlLabel
                control={
                  <Switch
                    checked={includeTools}
                    onChange={(e) => setIncludeTools(e.target.checked)}
                  />
                }
                label="包含工具"
              />
              <FormControlLabel
                control={
                  <Switch
                    checked={includeMetrics}
                    onChange={(e) => setIncludeMetrics(e.target.checked)}
                  />
                }
                label="包含指标"
              />
              <FormControlLabel
                control={
                  <Switch
                    checked={includeChecklist}
                    onChange={(e) => setIncludeChecklist(e.target.checked)}
                  />
                }
                label="包含检查清单"
              />
            </Box>
          </Box>

          {/* 操作按钮 */}
          <Box display="flex" gap={2} mb={3}>
            <Button
              variant="contained"
              onClick={handleConvert}
              disabled={isConverting || !content.trim()}
              startIcon={isConverting ? <CircularProgress size={20} /> : <TransformIcon />}
            >
              {isConverting ? '转换中...' : '转换为Skill格式'}
            </Button>
            <Button
              variant="outlined"
              onClick={handleAnalyze}
              disabled={!content.trim()}
              startIcon={<AutoAwesomeIcon />}
            >
              分析内容
            </Button>
            <Button
              variant="outlined"
              onClick={handleClear}
              startIcon={<ErrorIcon />}
            >
              清空
            </Button>
          </Box>

          {/* 错误提示 */}
          {error && (
            <Alert severity="error" sx={{ mb: 2 }}>
              {error}
            </Alert>
          )}

          {/* 分析结果 */}
          {analysisResult && (
            <Accordion>
              <AccordionSummary expandIcon={<ExpandMoreIcon />}>
                <Box display="flex" alignItems="center" gap={1}>
                  <AutoAwesomeIcon color="primary" />
                  <Typography variant="h6">内容分析结果</Typography>
                </Box>
              </AccordionSummary>
              <AccordionDetails>
                <Box mb={2}>
                  <Typography variant="subtitle1" gutterBottom>
                    内容特征
                  </Typography>
                  <Box display="flex" flexWrap="wrap" gap={1}>
                    <Chip
                      label={`长度: ${analysisResult.analysis.content_length} 字符`}
                      color="info"
                      size="small"
                    />
                    <Chip
                      label={`建议类型: ${analysisResult.analysis.suggested_skill_type}`}
                      color="primary"
                      size="small"
                    />
                    <Chip
                      label={`复杂度: ${analysisResult.analysis.complexity_level}`}
                      color="warning"
                      size="small"
                    />
                    <Chip
                      label={`预估时间: ${analysisResult.analysis.estimated_duration}`}
                      color="success"
                      size="small"
                    />
                  </Box>
                </Box>
                <Box mb={2}>
                  <Typography variant="subtitle1" gutterBottom>
                    内容检测
                  </Typography>
                  <List dense>
                    <ListItem>
                      <ListItemIcon>
                        {analysisResult.analysis.has_steps ? (
                          <CheckCircleIcon color="success" />
                        ) : (
                          <ErrorIcon color="error" />
                        )}
                      </ListItemIcon>
                      <ListItemText
                        primary="包含步骤"
                        secondary={analysisResult.analysis.has_steps ? '是' : '否'}
                      />
                    </ListItem>
                    <ListItem>
                      <ListItemIcon>
                        {analysisResult.analysis.has_tools ? (
                          <CheckCircleIcon color="success" />
                        ) : (
                          <ErrorIcon color="error" />
                        )}
                      </ListItemIcon>
                      <ListItemText
                        primary="包含工具"
                        secondary={analysisResult.analysis.has_tools ? '是' : '否'}
                      />
                    </ListItem>
                    <ListItem>
                      <ListItemIcon>
                        {analysisResult.analysis.has_metrics ? (
                          <CheckCircleIcon color="success" />
                        ) : (
                          <ErrorIcon color="error" />
                        )}
                      </ListItemIcon>
                      <ListItemText
                        primary="包含指标"
                        secondary={analysisResult.analysis.has_metrics ? '是' : '否'}
                      />
                    </ListItem>
                    <ListItem>
                      <ListItemIcon>
                        {analysisResult.analysis.has_checklist ? (
                          <CheckCircleIcon color="success" />
                        ) : (
                          <ErrorIcon color="error" />
                        )}
                      </ListItemIcon>
                      <ListItemText
                        primary="包含检查清单"
                        secondary={analysisResult.analysis.has_checklist ? '是' : '否'}
                      />
                    </ListItem>
                  </List>
                </Box>
                {analysisResult.suggestions.length > 0 && (
                  <Box>
                    <Typography variant="subtitle1" gutterBottom>
                      改进建议
                    </Typography>
                    <List dense>
                      {analysisResult.suggestions.map((suggestion: string, index: number) => (
                        <ListItem key={index}>
                          <ListItemIcon>
                            <InfoIcon color="info" />
                          </ListItemIcon>
                          <ListItemText primary={suggestion} />
                        </ListItem>
                      ))}
                    </List>
                  </Box>
                )}
              </AccordionDetails>
            </Accordion>
          )}
        </CardContent>
      </ConverterCard>

      {/* 转换结果 */}
      {conversionResult && (
        <Box>
          <Typography variant="h5" gutterBottom>
            转换结果
          </Typography>
          <SkillDisplay
            skillOutput={conversionResult}
            showActions={true}
            onExecute={(skillId) => console.log('执行技能:', skillId)}
            onEdit={(skillId) => console.log('编辑技能:', skillId)}
            onShare={(skillId) => console.log('分享技能:', skillId)}
            onDownload={(skillId) => console.log('下载技能:', skillId)}
          />
        </Box>
      )}
    </Box>
  );
};

export default SkillConverter;
