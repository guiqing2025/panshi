#!/usr/bin/env node

// 修复剩余组件的导入问题
const fs = require('fs');
const path = require('path');

// 需要修复的组件文件
const componentFiles = [
  'frontend/src/components/FileUpload/FileUploadDialog.tsx',
  'frontend/src/components/DocumentPreview/FullDocumentPreview.tsx',
  'frontend/src/components/DocumentPreview/SimpleDocumentPreview.tsx',
  'frontend/src/components/DocumentPreview/PDFPreview.tsx',
  'frontend/src/components/DocumentPreview/DocumentPreview.tsx',
  'frontend/src/components/ComplianceAnalysis/ComplianceAnalysis.tsx',
];

// 常用的Material-UI组件导入
const materialImports = `
import {
  Box,
  Card,
  CardContent,
  Typography,
  Button,
  Grid,
  IconButton,
  Chip,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  List,
  ListItem,
  ListItemText,
  ListItemSecondaryAction,
  Divider,
  Alert,
  CircularProgress,
  Paper,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Tooltip,
  Menu,
  MenuItem,
  TextField,
  FormControl,
  InputLabel,
  Select,
  LinearProgress,
  Accordion,
  AccordionSummary,
  AccordionDetails,
  Stepper,
  Step,
  StepLabel,
  StepContent,
} from '@mui/material';`;

// 常用的图标导入
const iconImports = `
import {
  Upload as UploadIcon,
  Download as DownloadIcon,
  Delete as DeleteIcon,
  Edit as EditIcon,
  View as ViewIcon,
  Close as CloseIcon,
  Add as AddIcon,
  Refresh as RefreshIcon,
  Search as SearchIcon,
  Filter as FilterIcon,
  Sort as SortIcon,
  MoreVert as MoreVertIcon,
  CheckCircle as CheckCircleIcon,
  Error as ErrorIcon,
  Warning as WarningIcon,
  Info as InfoIcon,
  Security as SecurityIcon,
  Assessment as AssessmentIcon,
  Description as DescriptionIcon,
  Folder as FolderIcon,
  File as FileIcon,
  Visibility as VisibilityIcon,
  VisibilityOff as VisibilityOffIcon,
} from '@mui/icons-material';`;

// 修复单个文件
function fixComponentFile(filePath) {
  try {
    if (!fs.existsSync(filePath)) {
      console.log(`文件不存在: ${filePath}`);
      return;
    }
    
    let content = fs.readFileSync(filePath, 'utf8');
    let modified = false;
    
    // 检查是否已经有Material-UI导入
    if (!content.includes('from \'@mui/material\'')) {
      // 找到第一个import语句的位置
      const firstImportIndex = content.indexOf('import');
      if (firstImportIndex !== -1) {
        // 在第一个import之前插入Material-UI导入
        const beforeFirstImport = content.substring(0, firstImportIndex);
        const afterFirstImport = content.substring(firstImportIndex);
        
        content = beforeFirstImport + materialImports + '\n' + iconImports + '\n' + afterFirstImport;
        modified = true;
        console.log(`添加Material-UI导入到: ${filePath}`);
      }
    }
    
    // 如果文件被修改，写回文件
    if (modified) {
      fs.writeFileSync(filePath, content, 'utf8');
      console.log(`✅ 文件已修复: ${filePath}`);
    } else {
      console.log(`⏭️ 文件无需修复: ${filePath}`);
    }
  } catch (error) {
    console.error(`处理文件时出错 ${filePath}:`, error.message);
  }
}

// 主函数
function main() {
  console.log('🔧 开始修复剩余组件的导入问题...\n');
  
  componentFiles.forEach(filePath => {
    fixComponentFile(filePath);
  });
  
  console.log('\n✅ 所有组件导入问题修复完成！');
}

// 运行修复
main();
