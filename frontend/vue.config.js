const { defineConfig } = require('@vue/cli-service')

module.exports = defineConfig({
  transpileDependencies: true,
  
  // 开发服务器配置
  devServer: {
    // 完全禁用WebSocket相关功能
    webSocketServer: false,
    hot: false,
    liveReload: false,
    
    // 设置正确的主机和端口
    host: '0.0.0.0',
    port: 8080,
    
    // 允许外部访问
    allowedHosts: 'all',
    
    // 禁用客户端WebSocket连接
    client: false,
    
    // 禁用进度显示
    devMiddleware: {
      writeToDisk: false
    },
    
    // 静态文件服务
    static: {
      watch: false
    }
  },
  
  // 配置webpack
  configureWebpack: {
    // 在开发环境中禁用热模块替换
    ...(process.env.NODE_ENV === 'development' && {
      devtool: 'eval-source-map',
      // 完全禁用HMR
      plugins: []
    }),
    
    // 生产环境优化
    ...(process.env.NODE_ENV === 'production' && {
      optimization: {
        splitChunks: {
          chunks: 'all',
          cacheGroups: {
            vendor: {
              test: /[\\/]node_modules[\\/]/,
              name: 'vendors',
              priority: 10,
              reuseExistingChunk: true
            },
            elementPlus: {
              test: /[\\/]node_modules[\\/]element-plus[\\/]/,
              name: 'element-plus',
              priority: 20
            }
          }
        }
      },
      performance: {
        hints: false,
        maxEntrypointSize: 512000,
        maxAssetSize: 512000
      }
    })
  },
  
  // 禁用文件监听
  chainWebpack: config => {
    if (process.env.NODE_ENV === 'development') {
      // 禁用HMR插件
      config.plugins.delete('hmr')
      config.plugins.delete('hot')
    }
    
    // 生产环境优化
    if (process.env.NODE_ENV === 'production') {
      // 移除console和debugger
      config.optimization.minimizer('terser').tap((args) => {
        args[0].terserOptions.compress.drop_console = true
        args[0].terserOptions.compress.drop_debugger = true
        return args
      })
      
      // 禁用source map以减少内存使用
      config.devtool(false)
    }
  },
  
  // 生产环境禁用source map
  productionSourceMap: false
})