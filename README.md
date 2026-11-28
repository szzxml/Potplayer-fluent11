# Fluent 11 for PotPlayer

一个原创的 Windows 11 风格 PotPlayer 皮肤，采用浅色 Fluent 视觉、矢量图标和真实圆角窗口边框。它不是对官方皮肤的修改。

![音频播放界面](docs/audio-panel.png)

## 功能

- 浅色 Fluent 界面、Segoe Fluent Icons 矢量按钮和 Windows 11 圆角边框
- 圆形专辑封面，支持内嵌封面、外部封面和无封面占位
- 音频标题、歌词与实时频谱
- 简单的十段均衡器，可通过面板按钮或 `F7` 打开
- 音频信息面板可收起，并可从标题栏恢复
- 自定义播放列表与专辑栏

![简单均衡器](docs/equalizer.png)

## 安装

1. 完全退出 PotPlayer。
2. 将 `Fluent 11.dsf` 复制到 PotPlayer 安装目录下的 `Skins` 文件夹。
3. 启动 PotPlayer，在皮肤设置中选择 **Fluent 11**。
4. 重启 PotPlayer 使设置生效。

也可以只复制 `Fluent11-source/` 中的文件到 `Skins`，或使用生成脚本重新构建。

## 从源码构建

需要 Windows、Python 3 和 Pillow。生成脚本会使用 Segoe Icons、Segoe UI 与微软雅黑字体。

```powershell
python -m pip install -r requirements.txt
python build_skin.py
```

脚本会重新生成 `Fluent11-source/` 和 `Fluent 11.dsf`。

## 目录说明

- `Fluent 11.dsf`：可直接安装的皮肤成品
- `Fluent11-source/`：XML、图片与字体相关资源
- `build_skin.py`：皮肤生成脚本
- `docs/`：界面预览图

## 许可证

本项目使用 [MIT License](LICENSE)。Fluent 11 是社区项目，与 Daum、Kakao 或 Microsoft 无隶属关系。
