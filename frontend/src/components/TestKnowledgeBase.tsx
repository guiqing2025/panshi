import React from 'react';
import { Box, Typography, Card, CardContent, Button } from '@mui/material';

const TestKnowledgeBase: React.FC = () => {
  return (
    <Box sx={{ p: 3 }}>
      <Typography variant="h4" sx={{ mb: 3 }}>
        文档库测试页面
      </Typography>
      
      <Card sx={{ mb: 3 }}>
        <CardContent>
          <Typography variant="h6" sx={{ mb: 2 }}>
            这是一个简化的文档库测试组件
          </Typography>
          <Typography variant="body1" sx={{ mb: 2 }}>
            如果你能看到这个页面，说明路由和基本渲染是正常的。
          </Typography>
          <Button variant="contained" color="primary">
            测试按钮
          </Button>
        </CardContent>
      </Card>
      
      <Card>
        <CardContent>
          <Typography variant="h6" sx={{ mb: 2 }}>
            调试信息
          </Typography>
          <Typography variant="body2" color="text.secondary">
            当前时间: {new Date().toLocaleString()}
          </Typography>
          <Typography variant="body2" color="text.secondary">
            组件状态: 正常渲染
          </Typography>
        </CardContent>
      </Card>
    </Box>
  );
};

export default TestKnowledgeBase;
