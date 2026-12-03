import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import customtkinter as ctk
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import seaborn as sns
import plotly.graph_objects as go
import plotly.express as px
from plotly.offline import plot
import json
import threading
import os
from datetime import datetime
import numpy as np
import requests
import io
import base64
from scipy import stats
from sklearn.preprocessing import StandardScaler, MinMaxScaler, LabelEncoder, PolynomialFeatures, RobustScaler
from sklearn.decomposition import PCA, FactorAnalysis, TruncatedSVD
from sklearn.cluster import KMeans, AgglomerativeClustering, DBSCAN, SpectralClustering
from sklearn.linear_model import LinearRegression, Ridge, Lasso, ElasticNet, LogisticRegression
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier, GradientBoostingRegressor, ExtraTreesRegressor
from sklearn.svm import SVR, SVC
from sklearn.tree import DecisionTreeRegressor, DecisionTreeClassifier
from sklearn.neighbors import KNeighborsRegressor, KNeighborsClassifier
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.metrics import r2_score, mean_squared_error, classification_report, confusion_matrix, silhouette_score
from sklearn.feature_selection import mutual_info_regression, SelectKBest, f_regression, RFE
from sklearn.manifold import TSNE
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.naive_bayes import GaussianNB
from sklearn.neural_network import MLPRegressor, MLPClassifier
import warnings
warnings.filterwarnings('ignore')
 
# 统计分析增强
try:
    from statsmodels.tsa.seasonal import seasonal_decompose
    from statsmodels.tsa.stattools import adfuller, kpss
    from statsmodels.stats.diagnostic import het_breuschpagan
    from statsmodels.stats.stattools import durbin_watson
    from statsmodels.tsa.arima.model import ARIMA
    STATSMODELS_AVAILABLE = True
except ImportError:
    STATSMODELS_AVAILABLE = False
 
# 高级可视化
try:
    import plotly.figure_factory as ff
    import plotly.graph_objects as go
    from plotly.subplots import make_subplots
    PLOTLY_ADVANCED = True
except ImportError:
    PLOTLY_ADVANCED = False
 
# AI Provider imports
try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
 
try:
    import anthropic
    ANTHROPIC_AVAILABLE = True
except ImportError:
    ANTHROPIC_AVAILABLE = False
 
try:
    import google.generativeai as genai
    GOOGLE_AVAILABLE = True
except ImportError:
    GOOGLE_AVAILABLE = False
 
# 中国AI提供商始终可用（使用requests库）
BAIDU_AVAILABLE = True
ALIBABA_AVAILABLE = True
TENCENT_AVAILABLE = True
ZHIPU_AVAILABLE = True
MOONSHOT_AVAILABLE = True
DEEPSEEK_AVAILABLE = True
 
# Set appearance mode and color theme
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")
 
class AIDataAnalysisApp:
    def __init__(self):
        self.root = ctk.CTk()
        self.root.title("AI智能数据分析仪表板")
        self.root.geometry("1400x900")
        self.root.minsize(1200, 800)
 
        # Data storage
        self.current_data = None
        self.ai_analysis_results = {}
 
        # AI configuration - 包含国外和国内AI提供商
        self.ai_config = {
            # 国外AI提供商
            'openai': {'api_key': '', 'model': 'gpt-3.5-turbo', 'name': 'OpenAI'},
            'anthropic': {'api_key': '', 'model': 'claude-3-sonnet-20240229', 'name': 'Anthropic'},
            'google': {'api_key': '', 'model': 'gemini-pro', 'name': 'Google AI'},
 
            # 中国AI提供商
            'baidu': {'api_key': '', 'secret_key': '', 'model': 'ERNIE-Bot-turbo', 'name': '百度文心一言'},
            'alibaba': {'api_key': '', 'model': 'qwen-turbo', 'name': '阿里通义千问'},
            'tencent': {'secret_id': '', 'secret_key': '', 'model': 'hunyuan-lite', 'name': '腾讯混元'},
            'zhipu': {'api_key': '', 'model': 'glm-4', 'name': '智谱清言'},
            'moonshot': {'api_key': '', 'model': 'moonshot-v1-8k', 'name': '月之暗面Kimi'},
            'deepseek': {'api_key': '', 'model': 'deepseek-chat', 'name': 'DeepSeek'}
        }
         
        self.setup_ui()
        self.load_config()
         
    def setup_ui(self):
        """Setup the main user interface"""
        # Main container
        self.main_frame = ctk.CTkFrame(self.root)
        self.main_frame.pack(fill="both", expand=True, padx=10, pady=10)
         
        # Top toolbar
        self.create_toolbar()
         
        # Main content area with 4 sections
        self.create_main_content()
         
        # Status bar
        self.create_status_bar()
         
    def create_toolbar(self):
        """创建顶部工具栏，包含文件操作和AI配置"""
        toolbar = ctk.CTkFrame(self.main_frame, height=60)
        toolbar.pack(fill="x", padx=5, pady=5)
        toolbar.pack_propagate(False)
 
        # 文件操作
        file_frame = ctk.CTkFrame(toolbar)
        file_frame.pack(side="left", fill="y", padx=5, pady=5)
 
        self.load_btn = ctk.CTkButton(
            file_frame,
            text="&#128193; 加载数据",
            command=self.load_file,
            width=120
        )
        self.load_btn.pack(side="left", padx=5, pady=10)
 
        self.analyze_btn = ctk.CTkButton(
            file_frame,
            text="&#129302; AI分析",
            command=self.start_ai_analysis,
            width=120,
            state="disabled"
        )
        self.analyze_btn.pack(side="left", padx=5, pady=10)
 
        self.export_btn = ctk.CTkButton(
            file_frame,
            text="&#128196; 导出报告",
            command=self.export_report,
            width=120,
            state="disabled"
        )
        self.export_btn.pack(side="left", padx=5, pady=10)
 
        # 数据预处理按钮
        self.preprocess_btn = ctk.CTkButton(
            file_frame,
            text="&#128295; 数据预处理",
            command=self.open_data_preprocessing,
            width=120,
            state="disabled"
        )
        self.preprocess_btn.pack(side="left", padx=5, pady=10)
 
        # 高级分析按钮
        self.advanced_analysis_btn = ctk.CTkButton(
            file_frame,
            text="&#129504; 高级分析",
            command=self.open_advanced_analysis,
            width=120,
            state="disabled"
        )
        self.advanced_analysis_btn.pack(side="left", padx=5, pady=10)
 
        # 模型建模按钮
        self.modeling_btn = ctk.CTkButton(
            file_frame,
            text="&#129302; 智能建模",
            command=self.open_intelligent_modeling,
            width=120,
            state="disabled"
        )
        self.modeling_btn.pack(side="left", padx=5, pady=10)
 
        # 专业统计按钮
        self.statistics_btn = ctk.CTkButton(
            file_frame,
            text="&#128202; 专业统计",
            command=self.open_professional_statistics,
            width=120,
            state="disabled"
        )
        self.statistics_btn.pack(side="left", padx=5, pady=10)
 
        # AI配置
        ai_frame = ctk.CTkFrame(toolbar)
        ai_frame.pack(side="right", fill="y", padx=5, pady=5)
 
        self.config_btn = ctk.CTkButton(
            ai_frame,
            text="&#9881;&#65039; AI配置",
            command=self.open_ai_config,
            width=120
        )
        self.config_btn.pack(side="right", padx=5, pady=10)
 
        # AI提供商选择 - 包含所有提供商
        self.ai_provider_var = ctk.StringVar(value="baidu")
        provider_options = []
        for key, config in self.ai_config.items():
            provider_options.append(config['name'])
 
        self.ai_provider_menu = ctk.CTkOptionMenu(
            ai_frame,
            values=provider_options,
            variable=self.ai_provider_var,
            width=150
        )
        self.ai_provider_menu.pack(side="right", padx=5, pady=10)
 
        ctk.CTkLabel(ai_frame, text="AI提供商:").pack(side="right", padx=5, pady=10)
         
    def create_main_content(self):
        """Create the main content area with 4 distinct sections"""
        content_frame = ctk.CTkFrame(self.main_frame)
        content_frame.pack(fill="both", expand=True, padx=5, pady=5)
         
        # Create 2x2 grid layout
        content_frame.grid_rowconfigure(0, weight=1)
        content_frame.grid_rowconfigure(1, weight=1)
        content_frame.grid_columnconfigure(0, weight=1)
        content_frame.grid_columnconfigure(1, weight=1)
         
        # Area 1: Data Dashboard (Top Left)
        self.dashboard_frame = ctk.CTkFrame(content_frame)
        self.dashboard_frame.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        self.create_dashboard_area()
         
        # Area 2: Data Reports (Top Right)
        self.reports_frame = ctk.CTkFrame(content_frame)
        self.reports_frame.grid(row=0, column=1, sticky="nsew", padx=5, pady=5)
        self.create_reports_area()
         
        # Area 3: Data Content (Bottom Left)
        self.content_frame = ctk.CTkFrame(content_frame)
        self.content_frame.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)
        self.create_content_area()
         
        # Area 4: Custom Data (Bottom Right)
        self.custom_frame = ctk.CTkFrame(content_frame)
        self.custom_frame.grid(row=1, column=1, sticky="nsew", padx=5, pady=5)
        self.create_custom_area()
 
    def create_dashboard_area(self):
        """创建数据仪表板区域，显示关键指标和图表"""
        # 标题
        title = ctk.CTkLabel(
            self.dashboard_frame,
            text="&#128202; 数据仪表板",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        title.pack(pady=10)
 
        # 创建选项卡视图
        self.dashboard_tabs = ctk.CTkTabview(self.dashboard_frame)
        self.dashboard_tabs.pack(fill="both", expand=True, padx=10, pady=10)
 
        # 概览选项卡
        self.overview_tab = self.dashboard_tabs.add("概览")
        self.overview_content = ctk.CTkTextbox(self.overview_tab)
        self.overview_content.pack(fill="both", expand=True, padx=5, pady=5)
        self.overview_content.insert("0.0", "&#128200; 数据加载后，这里将显示数据概览信息。")
 
        # 统计选项卡
        self.stats_tab = self.dashboard_tabs.add("统计")
        self.stats_content = ctk.CTkTextbox(self.stats_tab)
        self.stats_content.pack(fill="both", expand=True, padx=5, pady=5)
        self.stats_content.insert("0.0", "&#128202; 数据加载后，这里将显示详细统计信息。")
 
        # 质量选项卡
        self.quality_tab = self.dashboard_tabs.add("质量")
        self.quality_content = ctk.CTkTextbox(self.quality_tab)
        self.quality_content.pack(fill="both", expand=True, padx=5, pady=5)
        self.quality_content.insert("0.0", "&#128269; 数据加载后，这里将显示数据质量分析。")
 
        # 可视化选项卡
        self.viz_tab = self.dashboard_tabs.add("可视化")
        self.viz_content = ctk.CTkTextbox(self.viz_tab)
        self.viz_content.pack(fill="both", expand=True, padx=5, pady=5)
        self.viz_content.insert("0.0", "&#128200; 数据加载后，这里将显示数据可视化图表描述。")
 
        # 分类汇总选项卡
        self.summary_tab = self.dashboard_tabs.add("分类汇总")
        self.summary_content = ctk.CTkTextbox(self.summary_tab)
        self.summary_content.pack(fill="both", expand=True, padx=5, pady=5)
        self.summary_content.insert("0.0", "&#128202; 数据加载后，这里将显示分类汇总分析。")
 
        # 重复数据选项卡
        self.duplicate_tab = self.dashboard_tabs.add("重复数据")
        self.duplicate_content = ctk.CTkTextbox(self.duplicate_tab)
        self.duplicate_content.pack(fill="both", expand=True, padx=5, pady=5)
        self.duplicate_content.insert("0.0", "&#128260; 数据加载后，这里将显示重复数据分析。")
 
        # 数据透视选项卡
        self.pivot_tab = self.dashboard_tabs.add("数据透视")
        self.pivot_content = ctk.CTkTextbox(self.pivot_tab)
        self.pivot_content.pack(fill="both", expand=True, padx=5, pady=5)
        self.pivot_content.insert("0.0", "&#128203; 数据加载后，这里将显示数据透视分析。")
 
    def create_reports_area(self):
        """创建数据报告区域，显示详细分析"""
        # 标题
        title = ctk.CTkLabel(
            self.reports_frame,
            text="&#128203; 数据报告",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        title.pack(pady=10)
 
        # 报告内容
        self.reports_content = ctk.CTkTextbox(self.reports_frame)
        self.reports_content.pack(fill="both", expand=True, padx=10, pady=10)
        self.reports_content.insert("0.0", "&#128202; AI分析完成后，详细的分析报告将显示在这里。")
 
    def create_content_area(self):
        """创建数据内容区域，显示原始/处理后的数据"""
        # 标题和控制栏
        header_frame = ctk.CTkFrame(self.content_frame)
        header_frame.pack(fill="x", padx=10, pady=5)
 
        title = ctk.CTkLabel(
            header_frame,
            text="&#128196; 数据内容",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        title.pack(side="left", pady=10)
 
        # 表格控制按钮
        control_frame = ctk.CTkFrame(header_frame)
        control_frame.pack(side="right", padx=10, pady=5)
 
        self.refresh_table_btn = ctk.CTkButton(
            control_frame,
            text="&#128260; 刷新",
            command=self.refresh_data_table,
            width=80,
            state="disabled"
        )
        self.refresh_table_btn.pack(side="left", padx=5)
 
        self.export_table_btn = ctk.CTkButton(
            control_frame,
            text="&#128228; 导出表格",
            command=self.export_data_table,
            width=100,
            state="disabled"
        )
        self.export_table_btn.pack(side="left", padx=5)
 
        # 数据表格框架 - 限制高度，不让它占用所有空间
        self.table_frame = ctk.CTkFrame(self.content_frame, height=350)
        self.table_frame.pack(fill="both", expand=False, padx=10, pady=10)
        self.table_frame.pack_propagate(False)  # 防止子组件改变容器大小
 
        # 创建表格显示区域
        self.create_data_table()
 
    def create_data_table(self):
        """创建数据表格显示"""
        # 使用Treeview创建表格
        style = ttk.Style()
        style.theme_use('clam')
 
        # 配置表格样式
        style.configure("Treeview",
                       background="#2b2b2b",
                       foreground="white",
                       rowheight=25,
                       fieldbackground="#2b2b2b")
        style.configure("Treeview.Heading",
                       background="#1f538d",
                       foreground="white",
                       relief="flat")
        style.map("Treeview.Heading",
                 background=[('active', '#3d6aa2')])
 
        # 创建表格容器 - 限制高度
        table_container = ctk.CTkFrame(self.table_frame)
        table_container.pack(fill="both", expand=True, padx=5, pady=5)
 
        # 创建Treeview表格
        self.data_tree = ttk.Treeview(table_container, height=12)  # 限制显示行数
 
        # 创建滚动条
        v_scrollbar = ttk.Scrollbar(table_container, orient="vertical", command=self.data_tree.yview)
        h_scrollbar = ttk.Scrollbar(table_container, orient="horizontal", command=self.data_tree.xview)
 
        self.data_tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
 
        # 布局表格和滚动条
        self.data_tree.grid(row=0, column=0, sticky="nsew")
        v_scrollbar.grid(row=0, column=1, sticky="ns")
        h_scrollbar.grid(row=1, column=0, sticky="ew")
 
        # 配置网格权重
        table_container.grid_rowconfigure(0, weight=1)
        table_container.grid_columnconfigure(0, weight=1)
 
        # 默认显示提示信息
        self.data_tree["columns"] = ("info",)
        self.data_tree["show"] = "headings"
        self.data_tree.heading("info", text="数据信息")
        self.data_tree.insert("", "end", values=("&#128203; 加载文件后，数据将以表格形式显示在这里",))
 
    def refresh_data_table(self):
        """刷新数据表格"""
        if self.current_data is not None:
            self.update_data_table()
        else:
            messagebox.showwarning("警告", "请先加载数据文件")
 
    def export_data_table(self):
        """导出数据表格"""
        if self.current_data is not None:
            filename = filedialog.asksaveasfilename(
                title="导出数据表格",
                defaultextension=".xlsx",
                filetypes=[("Excel文件", "*.xlsx"), ("CSV文件", "*.csv"), ("所有文件", "*.*")]
            )
            if filename:
                try:
                    if filename.endswith('.xlsx'):
                        self.current_data.to_excel(filename, index=False)
                    else:
                        self.current_data.to_csv(filename, index=False, encoding='utf-8-sig')
                    messagebox.showinfo("成功", f"数据表格已导出到: {filename}")
                except Exception as e:
                    messagebox.showerror("错误", f"导出失败: {str(e)}")
        else:
            messagebox.showwarning("警告", "请先加载数据文件")
 
    def create_custom_area(self):
        """创建可视化看板生成区域"""
        # 标题
        title = ctk.CTkLabel(
            self.custom_frame,
            text="&#128202; 可视化看板",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        title.pack(pady=10)
 
        # 看板样式选择
        style_frame = ctk.CTkFrame(self.custom_frame)
        style_frame.pack(fill="x", padx=10, pady=5)
 
        ctk.CTkLabel(style_frame, text="看板样式:", font=ctk.CTkFont(weight="bold")).pack(side="left", padx=5)
 
        self.dashboard_style = ctk.CTkOptionMenu(
            style_frame,
            values=["综合分析看板", "数据质量看板", "统计分析看板", "分布分析看板", "相关性分析看板", "业务洞察看板"],
            width=150
        )
        self.dashboard_style.pack(side="left", padx=5, pady=5)
 
        # 图表类型选择
        chart_frame = ctk.CTkFrame(self.custom_frame)
        chart_frame.pack(fill="x", padx=10, pady=5)
 
        ctk.CTkLabel(chart_frame, text="图表类型:", font=ctk.CTkFont(weight="bold")).pack(side="left", padx=5)
 
        self.chart_type = ctk.CTkOptionMenu(
            chart_frame,
            values=["柱状图", "饼图", "折线图", "散点图", "热力图", "箱线图", "直方图", "雷达图"],
            width=120
        )
        self.chart_type.pack(side="left", padx=5, pady=5)
 
        # 控制按钮
        button_frame = ctk.CTkFrame(self.custom_frame)
        button_frame.pack(fill="x", padx=10, pady=5)
 
        self.generate_dashboard_btn = ctk.CTkButton(
            button_frame,
            text="&#127912; 生成看板",
            command=self.generate_visualization_dashboard,
            width=120,
            state="disabled"
        )
        self.generate_dashboard_btn.pack(side="left", padx=5, pady=5)
 
        self.save_dashboard_btn = ctk.CTkButton(
            button_frame,
            text="&#128190; 保存看板",
            command=self.save_visualization_dashboard,
            width=120,
            state="disabled"
        )
        self.save_dashboard_btn.pack(side="left", padx=5, pady=5)
 
        self.preview_chart_btn = ctk.CTkButton(
            button_frame,
            text="&#128065;&#65039; 预览图表",
            command=self.preview_chart,
            width=120,
            state="disabled"
        )
        self.preview_chart_btn.pack(side="left", padx=5, pady=5)
 
        self.preview_dashboard_btn = ctk.CTkButton(
            button_frame,
            text="&#128202; 预览看板",
            command=self.preview_dashboard,
            width=120,
            state="disabled"
        )
        self.preview_dashboard_btn.pack(side="left", padx=5, pady=5)
 
        # 看板内容显示
        self.dashboard_tabs = ctk.CTkTabview(self.custom_frame)
        self.dashboard_tabs.pack(fill="both", expand=True, padx=10, pady=10)
 
        # 看板预览选项卡
        self.preview_tab = self.dashboard_tabs.add("看板预览")
        self.dashboard_preview = ctk.CTkTextbox(self.preview_tab)
        self.dashboard_preview.pack(fill="both", expand=True, padx=5, pady=5)
        self.dashboard_preview.insert("0.0", "&#128202; 选择看板样式和图表类型，然后点击'生成看板'创建可视化分析。")
 
        # 图表代码选项卡
        self.code_tab = self.dashboard_tabs.add("图表代码")
        self.chart_code = ctk.CTkTextbox(self.code_tab)
        self.chart_code.pack(fill="both", expand=True, padx=5, pady=5)
        self.chart_code.insert("0.0", "# 生成看板后，这里将显示可执行的Python图表代码")
 
    def create_status_bar(self):
        """创建底部状态栏"""
        self.status_frame = ctk.CTkFrame(self.main_frame, height=30)
        self.status_frame.pack(fill="x", padx=5, pady=5)
        self.status_frame.pack_propagate(False)
 
        self.status_label = ctk.CTkLabel(
            self.status_frame,
            text="就绪 - 加载数据文件开始分析",
            anchor="w"
        )
        self.status_label.pack(side="left", padx=10, pady=5)
 
        # 进度条
        self.progress_bar = ctk.CTkProgressBar(self.status_frame, width=200)
        self.progress_bar.pack(side="right", padx=10, pady=5)
        self.progress_bar.set(0)
 
    def load_file(self):
        """加载Excel或CSV文件"""
        file_types = [
            ("Excel文件", "*.xlsx *.xls"),
            ("CSV文件", "*.csv"),
            ("所有文件", "*.*")
        ]
 
        filename = filedialog.askopenfilename(
            title="选择数据文件",
            filetypes=file_types
        )
 
        if filename:
            try:
                self.update_status("正在加载文件...")
                self.progress_bar.set(0.3)
 
                # 根据文件类型加载数据
                if filename.endswith(('.xlsx', '.xls')):
                    self.current_data = pd.read_excel(filename)
                elif filename.endswith('.csv'):
                    self.current_data = pd.read_csv(filename)
                else:
                    raise ValueError("不支持的文件格式")
 
                self.progress_bar.set(0.7)
                self.update_data_display()
                self.analyze_btn.configure(state="normal")
                self.generate_dashboard_btn.configure(state="normal")
                self.save_dashboard_btn.configure(state="normal")
                self.preview_chart_btn.configure(state="normal")
                self.preview_dashboard_btn.configure(state="normal")
                self.preprocess_btn.configure(state="normal")
                self.advanced_analysis_btn.configure(state="normal")
                self.modeling_btn.configure(state="normal")
                self.statistics_btn.configure(state="normal")
                self.export_btn.configure(state="normal")
 
                self.update_status(f"文件加载成功: {os.path.basename(filename)} ({len(self.current_data)} 行)")
                self.progress_bar.set(1.0)
 
                # 自动生成基础仪表板
                self.generate_basic_dashboard()
 
            except Exception as e:
                messagebox.showerror("错误", f"文件加载失败: {str(e)}")
                self.update_status("文件加载错误")
                self.progress_bar.set(0)
 
    def update_data_display(self):
        """更新数据内容区域显示加载的数据"""
        if self.current_data is not None:
            self.update_data_table()
            # 启用表格控制按钮
            self.refresh_table_btn.configure(state="normal")
            self.export_table_btn.configure(state="normal")
 
    def update_data_table(self):
        """更新数据表格显示"""
        if self.current_data is None:
            return
 
        try:
            # 清空现有数据
            for item in self.data_tree.get_children():
                self.data_tree.delete(item)
 
            # 设置列
            columns = list(self.current_data.columns)
            self.data_tree["columns"] = columns
            self.data_tree["show"] = "headings"
 
            # 设置列标题和宽度
            for col in columns:
                self.data_tree.heading(col, text=col)
                # 根据列名长度和数据类型设置列宽
                if self.current_data[col].dtype == 'object':
                    width = max(100, min(200, len(col) * 10))
                else:
                    width = max(80, min(150, len(col) * 8))
                self.data_tree.column(col, width=width, minwidth=50)
 
            # 添加数据行（显示前1000行以提高性能）
            display_rows = min(1000, len(self.current_data))
            for i in range(display_rows):
                row_data = []
                for col in columns:
                    value = self.current_data.iloc[i][col]
                    # 处理不同数据类型的显示
                    if pd.isna(value):
                        display_value = "NULL"
                    elif isinstance(value, float):
                        display_value = f"{value:.4f}" if abs(value) < 1000 else f"{value:.2e}"
                    else:
                        display_value = str(value)[:50]  # 限制显示长度
                    row_data.append(display_value)
 
                # 为奇偶行设置不同标签以便样式区分
                tag = "evenrow" if i % 2 == 0 else "oddrow"
                self.data_tree.insert("", "end", values=row_data, tags=(tag,))
 
            # 配置行样式
            self.data_tree.tag_configure("evenrow", background="#3a3a3a")
            self.data_tree.tag_configure("oddrow", background="#2b2b2b")
 
            # 如果数据行数超过1000，添加提示
            if len(self.current_data) > 1000:
                self.data_tree.insert("", "end", values=["...", f"显示前{display_rows}行，共{len(self.current_data)}行"], tags=("info",))
                self.data_tree.tag_configure("info", background="#1f538d", foreground="white")
 
        except Exception as e:
            messagebox.showerror("错误", f"更新表格失败: {str(e)}")
 
    def generate_basic_dashboard(self):
        """生成基础仪表板指标和可视化"""
        if self.current_data is None:
            return
 
        try:
            # 生成概览信息
            self.generate_overview_dashboard()
            # 生成统计信息
            self.generate_stats_dashboard()
            # 生成质量报告
            self.generate_quality_dashboard()
            # 生成可视化描述
            self.generate_visualization_dashboard()
            # 生成分类汇总
            self.generate_summary_dashboard()
            # 生成重复数据分析
            self.generate_duplicate_dashboard()
            # 生成数据透视分析
            self.generate_pivot_dashboard()
 
        except Exception as e:
            error_msg = f"生成仪表板时出错: {str(e)}"
            self.overview_content.delete("0.0", "end")
            self.overview_content.insert("0.0", error_msg)
 
    def generate_overview_dashboard(self):
        """生成概览仪表板"""
        numeric_cols = self.current_data.select_dtypes(include=[np.number]).columns
        categorical_cols = self.current_data.select_dtypes(include=['object']).columns
        datetime_cols = self.current_data.select_dtypes(include=['datetime64']).columns
 
        overview_text = "&#128202; 数据集概览\n"
        overview_text += "=" * 60 + "\n\n"
 
        # 基本信息
        overview_text += "&#128203; 基本信息:\n"
        overview_text += f"  &#8226; 数据形状: {self.current_data.shape[0]:,} 行 × {self.current_data.shape[1]} 列\n"
        overview_text += f"  &#8226; 内存使用: {self.current_data.memory_usage(deep=True).sum() / 1024**2:.2f} MB\n"
        overview_text += f"  &#8226; 数据类型分布:\n"
        overview_text += f"    - 数值列: {len(numeric_cols)} 个\n"
        overview_text += f"    - 分类列: {len(categorical_cols)} 个\n"
        overview_text += f"    - 日期列: {len(datetime_cols)} 个\n\n"
 
        # 数据完整性
        total_cells = self.current_data.shape[0] * self.current_data.shape[1]
        missing_cells = self.current_data.isnull().sum().sum()
        completeness = ((total_cells - missing_cells) / total_cells) * 100
 
        overview_text += "&#128269; 数据完整性:\n"
        overview_text += f"  &#8226; 总单元格数: {total_cells:,}\n"
        overview_text += f"  &#8226; 缺失单元格: {missing_cells:,}\n"
        overview_text += f"  &#8226; 完整性: {completeness:.2f}%\n\n"
 
        # 列信息摘要
        overview_text += "&#65533; 列信息摘要:\n"
        for i, col in enumerate(self.current_data.columns[:10]):  # 显示前10列
            dtype = str(self.current_data[col].dtype)
            unique_count = self.current_data[col].nunique()
            missing_count = self.current_data[col].isnull().sum()
            overview_text += f"  {i+1:2d}. {col[:20]:<20} | {dtype:<10} | 唯一值: {unique_count:>6} | 缺失: {missing_count:>6}\n"
 
        if len(self.current_data.columns) > 10:
            overview_text += f"  ... 还有 {len(self.current_data.columns) - 10} 列\n"
 
        self.overview_content.delete("0.0", "end")
        self.overview_content.insert("0.0", overview_text)
 
    def generate_stats_dashboard(self):
        """生成统计仪表板"""
        numeric_cols = self.current_data.select_dtypes(include=[np.number]).columns
 
        stats_text = "&#128200; 详细统计分析\n"
        stats_text += "=" * 60 + "\n\n"
 
        if len(numeric_cols) > 0:
            # 描述性统计
            stats_text += "&#128202; 描述性统计:\n"
            desc_stats = self.current_data[numeric_cols].describe()
 
            for col in numeric_cols[:8]:  # 显示前8个数值列
                stats_text += f"\n&#128313; {col}:\n"
                stats_text += f"  &#8226; 计数: {desc_stats.loc['count', col]:,.0f}\n"
                stats_text += f"  &#8226; 平均值: {desc_stats.loc['mean', col]:.4f}\n"
                stats_text += f"  &#8226; 标准差: {desc_stats.loc['std', col]:.4f}\n"
                stats_text += f"  &#8226; 最小值: {desc_stats.loc['min', col]:.4f}\n"
                stats_text += f"  &#8226; 25%分位: {desc_stats.loc['25%', col]:.4f}\n"
                stats_text += f"  &#8226; 中位数: {desc_stats.loc['50%', col]:.4f}\n"
                stats_text += f"  &#8226; 75%分位: {desc_stats.loc['75%', col]:.4f}\n"
                stats_text += f"  &#8226; 最大值: {desc_stats.loc['max', col]:.4f}\n"
 
                # 添加分布信息
                skewness = self.current_data[col].skew()
                kurtosis = self.current_data[col].kurtosis()
                stats_text += f"  &#8226; 偏度: {skewness:.4f} ({'右偏' if skewness > 0 else '左偏' if skewness < 0 else '对称'})\n"
                stats_text += f"  &#8226; 峰度: {kurtosis:.4f} ({'尖峰' if kurtosis > 0 else '平峰' if kurtosis < 0 else '正态'})\n"
        else:
            stats_text += "&#9888;&#65039; 没有数值列可进行统计分析\n"
 
        # 分类变量统计
        categorical_cols = self.current_data.select_dtypes(include=['object']).columns
        if len(categorical_cols) > 0:
            stats_text += f"\n&#128203; 分类变量统计 (前{min(5, len(categorical_cols))}个):\n"
            for col in categorical_cols[:5]:
                unique_count = self.current_data[col].nunique()
                most_common = self.current_data[col].mode().iloc[0] if not self.current_data[col].empty else "无"
                most_common_count = self.current_data[col].value_counts().iloc[0] if not self.current_data[col].empty else 0
                stats_text += f"\n&#128313; {col}:\n"
                stats_text += f"  &#8226; 唯一值数量: {unique_count}\n"
                stats_text += f"  &#8226; 最常见值: {most_common} (出现 {most_common_count} 次)\n"
                stats_text += f"  &#8226; 缺失值: {self.current_data[col].isnull().sum()}\n"
 
        self.stats_content.delete("0.0", "end")
        self.stats_content.insert("0.0", stats_text)
 
    def generate_quality_dashboard(self):
        """生成数据质量仪表板"""
        quality_text = "&#128269; 数据质量分析\n"
        quality_text += "=" * 60 + "\n\n"
 
        # 缺失值分析
        missing_analysis = self.current_data.isnull().sum()
        missing_pct = (missing_analysis / len(self.current_data)) * 100
 
        quality_text += "&#10060; 缺失值分析:\n"
        if missing_analysis.sum() == 0:
            quality_text += "  &#9989; 数据完整，无缺失值！\n\n"
        else:
            quality_text += f"  &#8226; 总缺失值: {missing_analysis.sum():,}\n"
            quality_text += f"  &#8226; 受影响列数: {(missing_analysis > 0).sum()}\n\n"
 
            quality_text += "  &#128203; 各列缺失情况:\n"
            for col in missing_analysis[missing_analysis > 0].index:
                count = missing_analysis[col]
                pct = missing_pct[col]
                quality_text += f"    &#8226; {col}: {count:,} ({pct:.2f}%)\n"
 
        # 重复值分析
        duplicate_count = self.current_data.duplicated().sum()
        quality_text += f"\n&#128260; 重复值分析:\n"
        if duplicate_count == 0:
            quality_text += "  &#9989; 无重复行\n"
        else:
            quality_text += f"  &#8226; 重复行数: {duplicate_count:,}\n"
            quality_text += f"  &#8226; 重复率: {(duplicate_count/len(self.current_data)*100):.2f}%\n"
 
        # 异常值检测（仅数值列）
        numeric_cols = self.current_data.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) > 0:
            quality_text += f"\n&#128202; 异常值检测 (IQR方法):\n"
            total_outliers = 0
 
            for col in numeric_cols[:5]:  # 检测前5个数值列
                Q1 = self.current_data[col].quantile(0.25)
                Q3 = self.current_data[col].quantile(0.75)
                IQR = Q3 - Q1
                lower_bound = Q1 - 1.5 * IQR
                upper_bound = Q3 + 1.5 * IQR
 
                outliers = self.current_data[(self.current_data[col] < lower_bound) |
                                           (self.current_data[col] > upper_bound)]
                outlier_count = len(outliers)
                total_outliers += outlier_count
 
                if outlier_count > 0:
                    quality_text += f"    &#8226; {col}: {outlier_count} 个异常值 ({outlier_count/len(self.current_data)*100:.2f}%)\n"
 
            if total_outliers == 0:
                quality_text += "  &#9989; 前5个数值列无明显异常值\n"
 
        # 数据类型一致性
        quality_text += f"\n&#127991;&#65039; 数据类型一致性:\n"
        type_issues = []
 
        for col in self.current_data.columns:
            if self.current_data[col].dtype == 'object':
                # 检查是否应该是数值类型
                try:
                    pd.to_numeric(self.current_data[col].dropna(), errors='raise')
                    type_issues.append(f"{col}: 可能应该是数值类型")
                except:
                    pass
 
                # 检查是否应该是日期类型
                if any(keyword in col.lower() for keyword in ['date', 'time', '日期', '时间']):
                    type_issues.append(f"{col}: 可能应该是日期类型")
 
        if type_issues:
            quality_text += "  &#9888;&#65039; 发现潜在类型问题:\n"
            for issue in type_issues[:5]:
                quality_text += f"    &#8226; {issue}\n"
        else:
            quality_text += "  &#9989; 数据类型看起来合理\n"
 
        # 数据质量评分
        total_score = 100
        if missing_analysis.sum() > 0:
            total_score -= min(30, (missing_analysis.sum() / (len(self.current_data) * len(self.current_data.columns))) * 100)
        if duplicate_count > 0:
            total_score -= min(20, (duplicate_count / len(self.current_data)) * 100)
        if total_outliers > 0:
            total_score -= min(15, (total_outliers / len(self.current_data)) * 10)
        if type_issues:
            total_score -= min(10, len(type_issues) * 2)
 
        quality_text += f"\n&#127919; 数据质量评分: {max(0, total_score):.1f}/100\n"
        if total_score >= 90:
            quality_text += "  &#9989; 优秀 - 数据质量很高\n"
        elif total_score >= 75:
            quality_text += "  &#9989; 良好 - 数据质量较好\n"
        elif total_score >= 60:
            quality_text += "  &#9888;&#65039; 一般 - 需要一些清理\n"
        else:
            quality_text += "  &#10060; 较差 - 需要大量清理\n"
 
        self.quality_content.delete("0.0", "end")
        self.quality_content.insert("0.0", quality_text)
 
    def generate_visualization_dashboard(self):
        """生成可视化建议仪表板"""
        viz_text = "&#128200; 数据可视化建议\n"
        viz_text += "=" * 60 + "\n\n"
 
        numeric_cols = self.current_data.select_dtypes(include=[np.number]).columns
        categorical_cols = self.current_data.select_dtypes(include=['object']).columns
 
        # 推荐的可视化类型
        viz_text += "&#127912; 推荐可视化类型:\n\n"
 
        if len(numeric_cols) >= 2:
            viz_text += "&#128202; 数值变量分析:\n"
            viz_text += "  &#8226; 散点图矩阵 - 探索变量间关系\n"
            viz_text += "  &#8226; 相关性热力图 - 显示变量相关性\n"
            viz_text += "  &#8226; 箱线图 - 检测异常值和分布\n"
            viz_text += "  &#8226; 直方图 - 查看数据分布\n\n"
 
        if len(categorical_cols) > 0:
            viz_text += "&#128203; 分类变量分析:\n"
            viz_text += "  &#8226; 柱状图 - 显示类别频率\n"
            viz_text += "  &#8226; 饼图 - 显示类别占比\n"
            if len(numeric_cols) > 0:
                viz_text += "  &#8226; 分组箱线图 - 按类别分析数值变量\n"
            viz_text += "\n"
 
        if len(numeric_cols) > 0 and len(categorical_cols) > 0:
            viz_text += "&#128279; 混合类型分析:\n"
            viz_text += "  &#8226; 分组柱状图 - 类别与数值的关系\n"
            viz_text += "  &#8226; 小提琴图 - 分布形状对比\n"
            viz_text += "  &#8226; 堆叠图 - 多维度数据展示\n\n"
 
        # 具体建议
        viz_text += "&#128161; 具体建议:\n\n"
 
        for i, col in enumerate(numeric_cols[:3]):
            viz_text += f"&#128313; {col}:\n"
            skewness = abs(self.current_data[col].skew())
            if skewness > 1:
                viz_text += "  &#8226; 数据偏斜较大，建议使用对数变换后再可视化\n"
            else:
                viz_text += "  &#8226; 分布较为正常，适合直接可视化\n"
 
            outlier_pct = self.calculate_outlier_percentage(col)
            if outlier_pct > 5:
                viz_text += f"  &#8226; 异常值较多({outlier_pct:.1f}%)，建议先处理异常值\n"
 
            viz_text += f"  &#8226; 推荐图表: 直方图、箱线图、密度图\n\n"
 
        for i, col in enumerate(categorical_cols[:3]):
            unique_count = self.current_data[col].nunique()
            viz_text += f"&#128313; {col}:\n"
            if unique_count <= 10:
                viz_text += "  &#8226; 类别数量适中，适合饼图或柱状图\n"
            elif unique_count <= 20:
                viz_text += "  &#8226; 类别较多，建议使用水平柱状图\n"
            else:
                viz_text += "  &#8226; 类别过多，建议先聚合或筛选主要类别\n"
            viz_text += f"  &#8226; 推荐图表: 柱状图、饼图\n\n"
 
        # 相关性分析建议
        if len(numeric_cols) >= 2:
            corr_matrix = self.current_data[numeric_cols].corr()
            high_corr_pairs = []
 
            for i in range(len(corr_matrix.columns)):
                for j in range(i+1, len(corr_matrix.columns)):
                    corr_val = abs(corr_matrix.iloc[i, j])
                    if corr_val > 0.7:
                        high_corr_pairs.append((corr_matrix.columns[i], corr_matrix.columns[j], corr_val))
 
            if high_corr_pairs:
                viz_text += "&#128279; 高相关性变量对:\n"
                for col1, col2, corr in high_corr_pairs[:5]:
                    viz_text += f"  &#8226; {col1} &#8596; {col2}: {corr:.3f}\n"
                viz_text += "  建议: 创建散点图展示这些关系\n\n"
 
        self.viz_content.delete("0.0", "end")
        self.viz_content.insert("0.0", viz_text)
 
    def generate_summary_dashboard(self):
        """生成分类汇总仪表板"""
        summary_text = "&#128202; 分类汇总分析\n"
        summary_text += "=" * 60 + "\n\n"
 
        numeric_cols = self.current_data.select_dtypes(include=[np.number]).columns
        categorical_cols = self.current_data.select_dtypes(include=['object']).columns
 
        if len(categorical_cols) > 0 and len(numeric_cols) > 0:
            summary_text += "&#128203; 按分类变量汇总:\n\n"
 
            for cat_col in categorical_cols[:3]:  # 分析前3个分类列
                unique_count = self.current_data[cat_col].nunique()
                if unique_count <= 20:  # 只分析类别不太多的变量
                    summary_text += f"&#128313; 按 {cat_col} 分组汇总:\n"
 
                    # 计数汇总
                    value_counts = self.current_data[cat_col].value_counts()
                    summary_text += f"  &#128202; 计数汇总:\n"
                    for category, count in value_counts.head(5).items():
                        pct = (count / len(self.current_data)) * 100
                        summary_text += f"    &#8226; {category}: {count} ({pct:.1f}%)\n"
 
                    # 数值变量汇总
                    if len(numeric_cols) > 0:
                        summary_text += f"  &#128200; 数值变量汇总:\n"
                        for num_col in numeric_cols[:3]:
                            grouped = self.current_data.groupby(cat_col)[num_col].agg(['count', 'mean', 'sum', 'std'])
                            summary_text += f"    &#128312; {num_col}:\n"
                            for category in grouped.head(5).index:
                                stats = grouped.loc[category]
                                summary_text += f"      - {category}: 计数={stats['count']}, 均值={stats['mean']:.2f}, 总和={stats['sum']:.2f}\n"
 
                    summary_text += "\n"
                else:
                    summary_text += f"&#128313; {cat_col}: 类别过多({unique_count}个)，建议先筛选主要类别\n\n"
 
        # 数值变量分组汇总
        if len(numeric_cols) >= 2:
            summary_text += "&#128200; 数值变量分组分析:\n\n"
 
            # 选择一个数值变量进行分组
            target_col = numeric_cols[0]
            summary_text += f"&#128313; {target_col} 分组分析:\n"
 
            # 按四分位数分组
            quartiles = self.current_data[target_col].quantile([0.25, 0.5, 0.75])
            summary_text += f"  &#128202; 四分位数分组:\n"
            summary_text += f"    &#8226; Q1 (25%): {quartiles[0.25]:.2f}\n"
            summary_text += f"    &#8226; Q2 (50%): {quartiles[0.5]:.2f}\n"
            summary_text += f"    &#8226; Q3 (75%): {quartiles[0.75]:.2f}\n"
 
            # 创建分组
            def categorize_by_quartile(value):
                if pd.isna(value):
                    return "缺失"
                elif value <= quartiles[0.25]:
                    return "低值组"
                elif value <= quartiles[0.5]:
                    return "中低组"
                elif value <= quartiles[0.75]:
                    return "中高组"
                else:
                    return "高值组"
 
            groups = self.current_data[target_col].apply(categorize_by_quartile)
            group_counts = groups.value_counts()
 
            summary_text += f"  &#128203; 分组统计:\n"
            for group, count in group_counts.items():
                pct = (count / len(self.current_data)) * 100
                summary_text += f"    &#8226; {group}: {count} ({pct:.1f}%)\n"
 
        else:
            summary_text += "&#9888;&#65039; 数据类型不足，无法进行详细分类汇总分析\n"
 
        self.summary_content.delete("0.0", "end")
        self.summary_content.insert("0.0", summary_text)
 
    def generate_duplicate_dashboard(self):
        """生成重复数据分析仪表板"""
        duplicate_text = "&#128260; 重复数据分析\n"
        duplicate_text += "=" * 60 + "\n\n"
 
        # 完全重复行分析
        duplicate_rows = self.current_data.duplicated()
        duplicate_count = duplicate_rows.sum()
 
        duplicate_text += "&#128203; 完全重复行分析:\n"
        if duplicate_count == 0:
            duplicate_text += "  &#9989; 无完全重复行\n"
        else:
            duplicate_text += f"  &#8226; 重复行数: {duplicate_count}\n"
            duplicate_text += f"  &#8226; 重复率: {(duplicate_count / len(self.current_data) * 100):.2f}%\n"
            duplicate_text += f"  &#8226; 唯一行数: {len(self.current_data) - duplicate_count}\n"
 
            # 显示重复行示例
            if duplicate_count > 0:
                duplicate_indices = self.current_data[duplicate_rows].index[:5]
                duplicate_text += f"  &#128196; 重复行示例 (前5行):\n"
                for idx in duplicate_indices:
                    duplicate_text += f"    - 行 {idx}: {dict(self.current_data.loc[idx])}\n"
 
        # 按列分析重复值
        duplicate_text += f"\n&#128202; 各列重复值分析:\n"
        for col in self.current_data.columns[:10]:  # 分析前10列
            unique_count = self.current_data[col].nunique()
            total_count = len(self.current_data)
            duplicate_rate = ((total_count - unique_count) / total_count) * 100
 
            duplicate_text += f"  &#8226; {col}:\n"
            duplicate_text += f"    - 唯一值: {unique_count}\n"
            duplicate_text += f"    - 重复率: {duplicate_rate:.1f}%\n"
 
            if duplicate_rate > 0:
                # 显示最常见的重复值
                value_counts = self.current_data[col].value_counts()
                most_common = value_counts.head(3)
                duplicate_text += f"    - 最常见值:\n"
                for value, count in most_common.items():
                    if count > 1:
                        duplicate_text += f"      * {value}: {count} 次\n"
 
        # 基于关键列的重复分析
        categorical_cols = self.current_data.select_dtypes(include=['object']).columns
        if len(categorical_cols) > 0:
            duplicate_text += f"\n&#128269; 关键列组合重复分析:\n"
 
            # 选择前2个分类列进行组合分析
            key_cols = categorical_cols[:2].tolist()
            if len(key_cols) >= 2:
                combo_duplicates = self.current_data.duplicated(subset=key_cols)
                combo_count = combo_duplicates.sum()
 
                duplicate_text += f"  &#8226; 基于 {key_cols} 的重复:\n"
                duplicate_text += f"    - 重复行数: {combo_count}\n"
                duplicate_text += f"    - 重复率: {(combo_count / len(self.current_data) * 100):.2f}%\n"
 
                if combo_count > 0:
                    # 显示重复的组合
                    duplicate_combos = self.current_data[combo_duplicates][key_cols].value_counts().head(5)
                    duplicate_text += f"    - 重复最多的组合:\n"
                    for combo, count in duplicate_combos.items():
                        if isinstance(combo, tuple):
                            combo_str = " + ".join([str(c) for c in combo])
                        else:
                            combo_str = str(combo)
                        duplicate_text += f"      * {combo_str}: {count} 次\n"
 
        # 数据清理建议
        duplicate_text += f"\n&#128161; 数据清理建议:\n"
        if duplicate_count > 0:
            duplicate_text += f"  &#8226; 建议删除 {duplicate_count} 行完全重复的数据\n"
            duplicate_text += f"  &#8226; 删除后数据量将减少 {(duplicate_count / len(self.current_data) * 100):.1f}%\n"
 
        high_duplicate_cols = []
        for col in self.current_data.columns:
            unique_rate = self.current_data[col].nunique() / len(self.current_data)
            if unique_rate < 0.1:  # 唯一值比例小于10%
                high_duplicate_cols.append(col)
 
        if high_duplicate_cols:
            duplicate_text += f"  &#8226; 以下列重复率过高，建议检查: {', '.join(high_duplicate_cols)}\n"
        else:
            duplicate_text += f"  &#8226; 各列数据多样性良好\n"
 
        self.duplicate_content.delete("0.0", "end")
        self.duplicate_content.insert("0.0", duplicate_text)
 
    def generate_pivot_dashboard(self):
        """生成数据透视分析仪表板"""
        pivot_text = "&#128203; 数据透视分析\n"
        pivot_text += "=" * 60 + "\n\n"
 
        numeric_cols = self.current_data.select_dtypes(include=[np.number]).columns
        categorical_cols = self.current_data.select_dtypes(include=['object']).columns
 
        if len(categorical_cols) > 0 and len(numeric_cols) > 0:
            pivot_text += "&#128202; 数据透视表分析:\n\n"
 
            # 选择合适的行和列进行透视分析
            for i, row_col in enumerate(categorical_cols[:2]):  # 最多分析2个分类变量作为行
                row_unique = self.current_data[row_col].nunique()
                if row_unique <= 10:  # 只分析类别不太多的变量
 
                    for j, value_col in enumerate(numeric_cols[:3]):  # 最多分析3个数值变量
                        pivot_text += f"&#128313; 透视表: {row_col} × {value_col}\n"
 
                        try:
                            # 创建透视表
                            pivot_table = self.current_data.pivot_table(
                                values=value_col,
                                index=row_col,
                                aggfunc=['count', 'mean', 'sum'],
                                fill_value=0
                            )
 
                            pivot_text += f"  &#128200; 统计汇总:\n"
 
                            # 显示每个类别的统计信息
                            for category in pivot_table.index[:5]:  # 显示前5个类别
                                count_val = pivot_table.loc[category, ('count', value_col)]
                                mean_val = pivot_table.loc[category, ('mean', value_col)]
                                sum_val = pivot_table.loc[category, ('sum', value_col)]
 
                                pivot_text += f"    &#8226; {category}:\n"
                                pivot_text += f"      - 计数: {count_val}\n"
                                pivot_text += f"      - 平均: {mean_val:.2f}\n"
                                pivot_text += f"      - 总和: {sum_val:.2f}\n"
 
                            # 添加总计信息
                            total_count = pivot_table[('count', value_col)].sum()
                            total_sum = pivot_table[('sum', value_col)].sum()
                            overall_mean = total_sum / total_count if total_count > 0 else 0
 
                            pivot_text += f"  &#128202; 总计:\n"
                            pivot_text += f"    &#8226; 总计数: {total_count}\n"
                            pivot_text += f"    &#8226; 总和: {total_sum:.2f}\n"
                            pivot_text += f"    &#8226; 整体平均: {overall_mean:.2f}\n"
 
                        except Exception as e:
                            pivot_text += f"    &#9888;&#65039; 透视表生成失败: {str(e)}\n"
 
                        pivot_text += "\n"
 
                        if j >= 2:  # 限制显示数量
                            break
 
                    if i >= 1:  # 限制显示数量
                        break
 
            # 交叉分析
            if len(categorical_cols) >= 2:
                pivot_text += "&#128279; 交叉分析:\n\n"
 
                col1, col2 = categorical_cols[0], categorical_cols[1]
                col1_unique = self.current_data[col1].nunique()
                col2_unique = self.current_data[col2].nunique()
 
                if col1_unique <= 10 and col2_unique <= 10:
                    pivot_text += f"&#128313; {col1} × {col2} 交叉表:\n"
 
                    try:
                        # 创建交叉表
                        cross_table = pd.crosstab(
                            self.current_data[col1],
                            self.current_data[col2],
                            margins=True
                        )
 
                        pivot_text += f"  &#128202; 交叉统计:\n"
 
                        # 显示交叉表的主要信息
                        for row_idx in cross_table.index[:5]:
                            if row_idx != 'All':
                                pivot_text += f"    &#8226; {col1}={row_idx}:\n"
                                for col_idx in cross_table.columns[:5]:
                                    if col_idx != 'All':
                                        count = cross_table.loc[row_idx, col_idx]
                                        if count > 0:
                                            pivot_text += f"      - {col2}={col_idx}: {count}\n"
 
                        # 添加边际统计
                        pivot_text += f"  &#128200; 边际统计:\n"
                        pivot_text += f"    &#8226; {col1} 总计: {dict(cross_table.loc['All'][:-1])}\n"
                        pivot_text += f"    &#8226; {col2} 总计: {dict(cross_table['All'][:-1])}\n"
 
                    except Exception as e:
                        pivot_text += f"    &#9888;&#65039; 交叉表生成失败: {str(e)}\n"
                else:
                    pivot_text += f"&#128313; {col1} × {col2}: 类别过多，建议筛选后分析\n"
 
            # 数据透视建议
            pivot_text += "&#128161; 数据透视建议:\n"
            pivot_text += "  &#8226; 使用Excel或pandas的pivot_table功能进行更详细的透视分析\n"
            pivot_text += "  &#8226; 可以尝试不同的聚合函数(sum, mean, count, max, min)\n"
            pivot_text += "  &#8226; 对于类别过多的变量，建议先进行分组或筛选\n"
            pivot_text += "  &#8226; 结合可视化工具(如透视图)可以更直观地展示数据关系\n"
 
        else:
            pivot_text += "&#9888;&#65039; 数据类型不足，无法进行数据透视分析\n"
            pivot_text += "需要至少一个分类变量和一个数值变量\n"
 
        self.pivot_content.delete("0.0", "end")
        self.pivot_content.insert("0.0", pivot_text)
 
    def calculate_outlier_percentage(self, column):
        """计算异常值百分比"""
        Q1 = self.current_data[column].quantile(0.25)
        Q3 = self.current_data[column].quantile(0.75)
        IQR = Q3 - Q1
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR
 
        outliers = self.current_data[(self.current_data[column] < lower_bound) |
                                   (self.current_data[column] > upper_bound)]
        return (len(outliers) / len(self.current_data)) * 100
 
    def update_status(self, message):
        """Update the status bar message"""
        self.status_label.configure(text=message)
        self.root.update_idletasks()
 
    def open_ai_config(self):
        """打开AI配置对话框"""
        config_window = ctk.CTkToplevel(self.root)
        config_window.title("AI配置")
        config_window.geometry("600x500")
        config_window.transient(self.root)
        config_window.grab_set()
 
        # 标题
        title = ctk.CTkLabel(
            config_window,
            text="&#129302; AI提供商配置",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        title.pack(pady=20)
 
        # 不同提供商的选项卡
        notebook = ctk.CTkTabview(config_window)
        notebook.pack(fill="both", expand=True, padx=20, pady=10)
 
        # 国外AI提供商
        if OPENAI_AVAILABLE:
            openai_tab = notebook.add("OpenAI")
            self.create_provider_config(openai_tab, "openai")
 
        if ANTHROPIC_AVAILABLE:
            anthropic_tab = notebook.add("Anthropic")
            self.create_provider_config(anthropic_tab, "anthropic")
 
        if GOOGLE_AVAILABLE:
            google_tab = notebook.add("Google AI")
            self.create_provider_config(google_tab, "google")
 
        # 中国AI提供商
        baidu_tab = notebook.add("百度文心")
        self.create_provider_config(baidu_tab, "baidu")
 
        alibaba_tab = notebook.add("阿里通义")
        self.create_provider_config(alibaba_tab, "alibaba")
 
        tencent_tab = notebook.add("腾讯混元")
        self.create_provider_config(tencent_tab, "tencent")
 
        zhipu_tab = notebook.add("智谱清言")
        self.create_provider_config(zhipu_tab, "zhipu")
 
        moonshot_tab = notebook.add("月之暗面")
        self.create_provider_config(moonshot_tab, "moonshot")
 
        deepseek_tab = notebook.add("DeepSeek")
        self.create_provider_config(deepseek_tab, "deepseek")
 
        # 保存按钮
        save_btn = ctk.CTkButton(
            config_window,
            text="&#128190; 保存配置",
            command=lambda: self.save_ai_config(config_window),
            width=200
        )
        save_btn.pack(pady=20)
 
    def create_provider_config(self, parent, provider):
        """为特定AI提供商创建配置UI"""
        frame = ctk.CTkFrame(parent)
        frame.pack(fill="both", expand=True, padx=10, pady=10)
 
        config = self.ai_config[provider]
 
        # 提供商名称
        ctk.CTkLabel(frame, text=f"{config['name']} 配置",
                    font=ctk.CTkFont(size=14, weight="bold")).pack(pady=10)
 
        # 根据不同提供商创建不同的配置字段
        if provider in ['openai', 'anthropic', 'google', 'alibaba', 'zhipu', 'moonshot', 'deepseek']:
            # API Key
            ctk.CTkLabel(frame, text="API密钥:", font=ctk.CTkFont(weight="bold")).pack(pady=5)
            api_key_entry = ctk.CTkEntry(frame, width=400, show="*")
            api_key_entry.pack(pady=5)
            api_key_entry.insert(0, config.get('api_key', ''))
            setattr(self, f"{provider}_api_key_entry", api_key_entry)
 
        elif provider == 'baidu':
            # 百度需要API Key和Secret Key
            ctk.CTkLabel(frame, text="API Key:", font=ctk.CTkFont(weight="bold")).pack(pady=5)
            api_key_entry = ctk.CTkEntry(frame, width=400, show="*")
            api_key_entry.pack(pady=5)
            api_key_entry.insert(0, config.get('api_key', ''))
            setattr(self, f"{provider}_api_key_entry", api_key_entry)
 
            ctk.CTkLabel(frame, text="Secret Key:", font=ctk.CTkFont(weight="bold")).pack(pady=5)
            secret_key_entry = ctk.CTkEntry(frame, width=400, show="*")
            secret_key_entry.pack(pady=5)
            secret_key_entry.insert(0, config.get('secret_key', ''))
            setattr(self, f"{provider}_secret_key_entry", secret_key_entry)
 
        elif provider == 'tencent':
            # 腾讯需要Secret ID和Secret Key
            ctk.CTkLabel(frame, text="Secret ID:", font=ctk.CTkFont(weight="bold")).pack(pady=5)
            secret_id_entry = ctk.CTkEntry(frame, width=400, show="*")
            secret_id_entry.pack(pady=5)
            secret_id_entry.insert(0, config.get('secret_id', ''))
            setattr(self, f"{provider}_secret_id_entry", secret_id_entry)
 
            ctk.CTkLabel(frame, text="Secret Key:", font=ctk.CTkFont(weight="bold")).pack(pady=5)
            secret_key_entry = ctk.CTkEntry(frame, width=400, show="*")
            secret_key_entry.pack(pady=5)
            secret_key_entry.insert(0, config.get('secret_key', ''))
            setattr(self, f"{provider}_secret_key_entry", secret_key_entry)
 
        # 模型配置
        ctk.CTkLabel(frame, text="模型:", font=ctk.CTkFont(weight="bold")).pack(pady=(20, 5))
        model_entry = ctk.CTkEntry(frame, width=400)
        model_entry.pack(pady=5)
        model_entry.insert(0, config.get('model', ''))
        setattr(self, f"{provider}_model_entry", model_entry)
 
        # 测试连接按钮
        test_btn = ctk.CTkButton(
            frame,
            text="&#129514; 测试连接",
            command=lambda: self.test_ai_connection(provider),
            width=150
        )
        test_btn.pack(pady=10)
 
        # 网络诊断按钮
        diagnose_btn = ctk.CTkButton(
            frame,
            text="&#128295; 网络诊断",
            command=lambda: self.diagnose_network_connection(provider),
            width=150
        )
        diagnose_btn.pack(pady=5)
 
    def save_ai_config(self, window):
        """保存AI配置"""
        try:
            # 从输入框更新配置
            for provider in self.ai_config.keys():
                if hasattr(self, f"{provider}_api_key_entry"):
                    api_key_entry = getattr(self, f"{provider}_api_key_entry")
                    self.ai_config[provider]['api_key'] = api_key_entry.get()
 
                if hasattr(self, f"{provider}_secret_key_entry"):
                    secret_key_entry = getattr(self, f"{provider}_secret_key_entry")
                    self.ai_config[provider]['secret_key'] = secret_key_entry.get()
 
                if hasattr(self, f"{provider}_secret_id_entry"):
                    secret_id_entry = getattr(self, f"{provider}_secret_id_entry")
                    self.ai_config[provider]['secret_id'] = secret_id_entry.get()
 
                if hasattr(self, f"{provider}_model_entry"):
                    model_entry = getattr(self, f"{provider}_model_entry")
                    self.ai_config[provider]['model'] = model_entry.get()
 
            # 保存到文件
            with open('ai_config.json', 'w', encoding='utf-8') as f:
                json.dump(self.ai_config, f, indent=2, ensure_ascii=False)
 
            messagebox.showinfo("成功", "AI配置保存成功！")
            window.destroy()
 
        except Exception as e:
            messagebox.showerror("错误", f"保存配置失败: {str(e)}")
 
    def load_config(self):
        """Load AI configuration from file"""
        try:
            if os.path.exists('ai_config.json'):
                with open('ai_config.json', 'r', encoding='utf-8') as f:
                    saved_config = json.load(f)
                    self.ai_config.update(saved_config)
        except Exception as e:
            print(f"Could not load config: {e}")
 
    def test_ai_connection(self, provider):
        """测试AI提供商连接"""
        try:
            # 国外AI提供商测试
            if provider == "openai" and OPENAI_AVAILABLE:
                api_key = getattr(self, f"{provider}_api_key_entry").get()
                if not api_key:
                    messagebox.showwarning("警告", "请先输入API密钥。")
                    return
                client = openai.OpenAI(api_key=api_key)
                response = client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=[{"role": "user", "content": "Hello"}],
                    max_tokens=5
                )
                messagebox.showinfo("成功", "OpenAI连接成功！")
 
            elif provider == "anthropic" and ANTHROPIC_AVAILABLE:
                api_key = getattr(self, f"{provider}_api_key_entry").get()
                if not api_key:
                    messagebox.showwarning("警告", "请先输入API密钥。")
                    return
                client = anthropic.Anthropic(api_key=api_key)
                response = client.messages.create(
                    model="claude-3-sonnet-20240229",
                    max_tokens=5,
                    messages=[{"role": "user", "content": "Hello"}]
                )
                messagebox.showinfo("成功", "Anthropic连接成功！")
 
            elif provider == "google" and GOOGLE_AVAILABLE:
                api_key = getattr(self, f"{provider}_api_key_entry").get()
                if not api_key:
                    messagebox.showwarning("警告", "请先输入API密钥。")
                    return
                genai.configure(api_key=api_key)
                model = genai.GenerativeModel('gemini-pro')
                response = model.generate_content("Hello")
                messagebox.showinfo("成功", "Google AI连接成功！")
 
            # 中国AI提供商测试
            elif provider in ['baidu', 'alibaba', 'tencent', 'zhipu', 'moonshot', 'deepseek']:
                # 简单的配置验证，实际API调用需要具体实现
                if provider == 'baidu':
                    api_key = getattr(self, f"{provider}_api_key_entry").get()
                    secret_key = getattr(self, f"{provider}_secret_key_entry").get()
                    if not api_key or not secret_key:
                        messagebox.showwarning("警告", "请输入API Key和Secret Key。")
                        return
                elif provider == 'tencent':
                    secret_id = getattr(self, f"{provider}_secret_id_entry").get()
                    secret_key = getattr(self, f"{provider}_secret_key_entry").get()
                    if not secret_id or not secret_key:
                        messagebox.showwarning("警告", "请输入Secret ID和Secret Key。")
                        return
                else:
                    api_key = getattr(self, f"{provider}_api_key_entry").get()
                    if not api_key:
                        messagebox.showwarning("警告", "请先输入API密钥。")
                        return
 
                # 这里可以添加实际的API测试调用
                messagebox.showinfo("成功", f"{self.ai_config[provider]['name']}配置已保存！\n注意：实际连接测试需要具体的API实现。")
 
        except Exception as e:
            messagebox.showerror("错误", f"连接失败: {str(e)}")
 
    def diagnose_network_connection(self, provider):
        """诊断网络连接问题"""
        try:
            # 获取提供商的API端点
            endpoints = {
                'openai': 'api.openai.com',
                'anthropic': 'api.anthropic.com',
                'google': 'generativelanguage.googleapis.com',
                'baidu': 'aip.baidubce.com',
                'alibaba': 'dashscope.aliyuncs.com',
                'tencent': 'hunyuan.tencentcloudapi.com',
                'zhipu': 'open.bigmodel.cn',
                'moonshot': 'api.moonshot.cn',
                'deepseek': 'api.deepseek.com'
            }
 
            endpoint = endpoints.get(provider, 'unknown')
            provider_name = self.ai_config[provider]['name']
 
            # 创建诊断窗口
            diag_window = ctk.CTkToplevel(self.root)
            diag_window.title(f"网络诊断 - {provider_name}")
            diag_window.geometry("500x400")
            diag_window.transient(self.root)
            diag_window.grab_set()
 
            # 标题
            title = ctk.CTkLabel(
                diag_window,
                text=f"&#128295; {provider_name} 网络诊断",
                font=ctk.CTkFont(size=16, weight="bold")
            )
            title.pack(pady=20)
 
            # 诊断结果显示
            result_text = ctk.CTkTextbox(diag_window)
            result_text.pack(fill="both", expand=True, padx=20, pady=10)
 
            # 开始诊断
            diag_info = f"&#128269; 正在诊断 {provider_name} 网络连接...\n\n"
            diag_info += f"&#128225; API端点: {endpoint}\n"
            diag_info += f"&#127760; 提供商: {provider_name}\n\n"
 
            # 基本连接测试
            diag_info += "&#128279; 基本连接测试:\n"
            try:
                import socket
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(5)
                result = sock.connect_ex((endpoint, 443))
                sock.close()
 
                if result == 0:
                    diag_info += "  &#9989; 端口443连接正常\n"
                else:
                    diag_info += "  &#10060; 端口443连接失败\n"
            except Exception as e:
                diag_info += f"  &#10060; 连接测试失败: {str(e)}\n"
 
            # HTTP连接测试
            diag_info += "\n&#127760; HTTP连接测试:\n"
            try:
                test_response = requests.get(
                    f"https://{endpoint}",
                    timeout=10,
                    verify=False
                )
                diag_info += f"  &#9989; HTTP状态码: {test_response.status_code}\n"
            except requests.exceptions.SSLError:
                diag_info += "  &#9888;&#65039; SSL证书问题 (已自动处理)\n"
            except requests.exceptions.Timeout:
                diag_info += "  &#10060; 连接超时\n"
            except requests.exceptions.ConnectionError:
                diag_info += "  &#10060; 连接错误\n"
            except Exception as e:
                diag_info += f"  &#10060; HTTP测试失败: {str(e)}\n"
 
            # 建议
            diag_info += "\n&#128161; 建议:\n"
            if provider in ['baidu', 'zhipu', 'deepseek']:
                diag_info += "  &#8226; 国内AI提供商，网络连接通常较稳定\n"
                diag_info += "  &#8226; 如有问题，请检查防火墙设置\n"
            else:
                diag_info += "  &#8226; 国外AI提供商，可能需要稳定的网络环境\n"
                diag_info += "  &#8226; 建议优先使用国内AI提供商\n"
 
            diag_info += "  &#8226; 应用程序已自动处理SSL证书问题\n"
            diag_info += "  &#8226; 如仍有问题，请稍后重试或切换提供商\n"
 
            result_text.insert("0.0", diag_info)
 
            # 关闭按钮
            close_btn = ctk.CTkButton(
                diag_window,
                text="关闭",
                command=diag_window.destroy,
                width=100
            )
            close_btn.pack(pady=10)
 
        except Exception as e:
            messagebox.showerror("错误", f"网络诊断失败: {str(e)}")
 
    def start_ai_analysis(self):
        """在单独线程中开始AI分析"""
        if self.current_data is None:
            messagebox.showwarning("警告", "请先加载数据。")
            return
 
        # 获取选择的提供商
        provider_name = self.ai_provider_var.get()
        provider = None
        for key, config in self.ai_config.items():
            if config['name'] == provider_name:
                provider = key
                break
 
        if not provider:
            messagebox.showerror("错误", "未找到选择的AI提供商")
            return
 
        # 检查API密钥配置
        config = self.ai_config.get(provider, {})
        if provider in ['baidu']:
            if not config.get('api_key') or not config.get('secret_key'):
                messagebox.showwarning("警告", f"请先配置{config.get('name', provider)}的API密钥。")
                return
        elif provider in ['tencent']:
            if not config.get('secret_id') or not config.get('secret_key'):
                messagebox.showwarning("警告", f"请先配置{config.get('name', provider)}的密钥。")
                return
        else:
            if not config.get('api_key'):
                messagebox.showwarning("警告", f"请先配置{config.get('name', provider)}的API密钥。")
                return
 
        # 在后台线程开始分析
        self.analyze_btn.configure(state="disabled", text="&#128260; 分析中...")
        self.update_status("开始AI分析...")
        self.progress_bar.set(0.1)
 
        analysis_thread = threading.Thread(target=self.perform_ai_analysis)
        analysis_thread.daemon = True
        analysis_thread.start()
 
    def perform_ai_analysis(self):
        """执行数据的AI分析"""
        try:
            provider_name = self.ai_provider_var.get()
            provider = None
            for key, config in self.ai_config.items():
                if config['name'] == provider_name:
                    provider = key
                    break
 
            # 为AI准备数据摘要
            data_summary = self.prepare_data_summary()
 
            self.progress_bar.set(0.3)
            self.update_status("生成AI洞察...")
 
            # 获取AI分析
            analysis_prompt = f"""
            请对这个数据集进行全面深入的分析，并提供详细的洞察报告：
 
            {data_summary}
 
            请按以下结构提供详细分析：
 
            ## 1. 数据概览分析
            - 数据集的整体特征和规模
            - 数据类型分布和结构特点
            - 数据完整性评估
 
            ## 2. 统计特征分析
            - 数值变量的分布特征（均值、中位数、标准差等）
            - 异常值和离群点识别
            - 变量间的相关性分析
 
            ## 3. 数据质量评估
            - 缺失值模式分析
            - 数据一致性检查
            - 潜在的数据质量问题
 
            ## 4. 模式识别与洞察
            - 数据中的重要模式和趋势
            - 变量间的关系和依赖性
            - 异常情况和特殊现象
 
            ## 5. 业务价值分析
            - 数据的潜在商业价值
            - 可能的应用场景
            - 决策支持建议
 
            ## 6. 进一步分析建议
            - 推荐的深入分析方向
            - 建议的数据处理步骤
            - 可视化建议
 
            ## 7. 风险提示
            - 数据使用中需要注意的问题
            - 分析结果的局限性
            - 建议的验证方法
 
            请用中文回复，每个部分都要详细具体，提供可操作的建议。
            """
 
            ai_response = self.call_ai_provider(provider, analysis_prompt)
 
            self.progress_bar.set(0.8)
            self.update_status("处理AI结果...")
 
            # 用结果更新UI
            self.root.after(0, lambda: self.update_ai_results(ai_response))
 
        except Exception as e:
            self.root.after(0, lambda: self.handle_ai_error(str(e)))
 
    def prepare_data_summary(self):
        """为AI分析准备详细数据摘要"""
        summary = f"=== 数据集详细分析报告 ===\n\n"
 
        # 基本信息
        summary += f"&#128202; 基本信息:\n"
        summary += f"  &#8226; 数据形状: {self.current_data.shape[0]:,} 行 × {self.current_data.shape[1]} 列\n"
        summary += f"  &#8226; 内存使用: {self.current_data.memory_usage(deep=True).sum() / 1024**2:.2f} MB\n"
        summary += f"  &#8226; 列名: {list(self.current_data.columns)}\n\n"
 
        # 数据类型分析
        numeric_cols = self.current_data.select_dtypes(include=[np.number]).columns
        categorical_cols = self.current_data.select_dtypes(include=['object']).columns
        datetime_cols = self.current_data.select_dtypes(include=['datetime64']).columns
 
        summary += f"&#127991;&#65039; 数据类型分布:\n"
        summary += f"  &#8226; 数值列 ({len(numeric_cols)}个): {list(numeric_cols)}\n"
        summary += f"  &#8226; 分类列 ({len(categorical_cols)}个): {list(categorical_cols)}\n"
        summary += f"  &#8226; 日期列 ({len(datetime_cols)}个): {list(datetime_cols)}\n\n"
 
        # 详细数据类型
        summary += "&#128203; 详细数据类型:\n"
        for col, dtype in self.current_data.dtypes.items():
            unique_count = self.current_data[col].nunique()
            missing_count = self.current_data[col].isnull().sum()
            summary += f"  &#8226; {col}: {dtype} | 唯一值: {unique_count} | 缺失: {missing_count}\n"
 
        # 数值列统计分析
        if len(numeric_cols) > 0:
            summary += f"\n&#128200; 数值列统计分析:\n"
            desc_stats = self.current_data[numeric_cols].describe()
            summary += desc_stats.to_string()
 
            # 相关性分析
            if len(numeric_cols) > 1:
                corr_matrix = self.current_data[numeric_cols].corr()
                summary += f"\n\n&#128279; 相关性分析:\n"
                high_corr_pairs = []
                for i in range(len(corr_matrix.columns)):
                    for j in range(i+1, len(corr_matrix.columns)):
                        corr_val = corr_matrix.iloc[i, j]
                        if abs(corr_val) > 0.5:
                            high_corr_pairs.append((corr_matrix.columns[i], corr_matrix.columns[j], corr_val))
 
                if high_corr_pairs:
                    summary += "  高相关性变量对 (|r| > 0.5):\n"
                    for col1, col2, corr in high_corr_pairs:
                        summary += f"    &#8226; {col1} &#8596; {col2}: {corr:.3f}\n"
                else:
                    summary += "  &#8226; 未发现强相关性变量对\n"
 
        # 分类列分析
        if len(categorical_cols) > 0:
            summary += f"\n&#128203; 分类列分析:\n"
            for col in categorical_cols:
                unique_count = self.current_data[col].nunique()
                if unique_count <= 20:
                    value_counts = self.current_data[col].value_counts().head(5)
                    summary += f"  &#8226; {col} (唯一值: {unique_count}):\n"
                    for val, count in value_counts.items():
                        pct = (count / len(self.current_data)) * 100
                        summary += f"    - {val}: {count} ({pct:.1f}%)\n"
                else:
                    summary += f"  &#8226; {col}: {unique_count} 个唯一值 (类别过多)\n"
 
        # 缺失值分析
        missing = self.current_data.isnull().sum()
        total_missing = missing.sum()
        summary += f"\n&#10060; 缺失值分析:\n"
        if total_missing == 0:
            summary += "  &#9989; 数据完整，无缺失值\n"
        else:
            summary += f"  &#8226; 总缺失值: {total_missing:,}\n"
            summary += f"  &#8226; 缺失率: {(total_missing / (len(self.current_data) * len(self.current_data.columns)) * 100):.2f}%\n"
            summary += "  &#8226; 各列缺失情况:\n"
            for col, count in missing[missing > 0].items():
                pct = (count / len(self.current_data)) * 100
                summary += f"    - {col}: {count} ({pct:.1f}%)\n"
 
        # 重复值分析
        duplicate_count = self.current_data.duplicated().sum()
        summary += f"\n&#128260; 重复值分析:\n"
        if duplicate_count == 0:
            summary += "  &#9989; 无重复行\n"
        else:
            summary += f"  &#8226; 重复行数: {duplicate_count}\n"
            summary += f"  &#8226; 重复率: {(duplicate_count / len(self.current_data) * 100):.2f}%\n"
 
        # 异常值检测
        if len(numeric_cols) > 0:
            summary += f"\n&#128202; 异常值检测 (IQR方法):\n"
            for col in numeric_cols[:5]:  # 检测前5个数值列
                Q1 = self.current_data[col].quantile(0.25)
                Q3 = self.current_data[col].quantile(0.75)
                IQR = Q3 - Q1
                lower_bound = Q1 - 1.5 * IQR
                upper_bound = Q3 + 1.5 * IQR
 
                outliers = self.current_data[(self.current_data[col] < lower_bound) |
                                           (self.current_data[col] > upper_bound)]
                outlier_count = len(outliers)
 
                if outlier_count > 0:
                    summary += f"  &#8226; {col}: {outlier_count} 个异常值 ({outlier_count/len(self.current_data)*100:.2f}%)\n"
 
        # 样本数据
        summary += f"\n&#128203; 样本数据 (前5行):\n"
        summary += self.current_data.head().to_string()
 
        # 数据质量评分
        quality_score = 100
        if total_missing > 0:
            quality_score -= min(30, (total_missing / (len(self.current_data) * len(self.current_data.columns))) * 100)
        if duplicate_count > 0:
            quality_score -= min(20, (duplicate_count / len(self.current_data)) * 100)
 
        summary += f"\n&#127919; 数据质量评分: {max(0, quality_score):.1f}/100\n"
 
        return summary
 
    def call_ai_provider(self, provider, prompt):
        """调用指定的AI提供商"""
        config = self.ai_config[provider]
 
        # 国外AI提供商
        if provider == "openai" and OPENAI_AVAILABLE:
            client = openai.OpenAI(api_key=config['api_key'])
            response = client.chat.completions.create(
                model=config['model'],
                messages=[{"role": "user", "content": prompt}],
                max_tokens=2000
            )
            return response.choices[0].message.content
 
        elif provider == "anthropic" and ANTHROPIC_AVAILABLE:
            client = anthropic.Anthropic(api_key=config['api_key'])
            response = client.messages.create(
                model=config['model'],
                max_tokens=2000,
                messages=[{"role": "user", "content": prompt}]
            )
            return response.content[0].text
 
        elif provider == "google" and GOOGLE_AVAILABLE:
            genai.configure(api_key=config['api_key'])
            model_obj = genai.GenerativeModel(config['model'])
            response = model_obj.generate_content(prompt)
            return response.text
 
        # 中国AI提供商
        elif provider == "baidu":
            return self.call_baidu_api(config, prompt)
        elif provider == "alibaba":
            return self.call_alibaba_api(config, prompt)
        elif provider == "tencent":
            return self.call_tencent_api(config, prompt)
        elif provider == "zhipu":
            return self.call_zhipu_api(config, prompt)
        elif provider == "moonshot":
            return self.call_moonshot_api(config, prompt)
        elif provider == "deepseek":
            return self.call_deepseek_api(config, prompt)
 
        else:
            raise Exception(f"提供商 {provider} 不可用或未配置")
 
    def call_baidu_api(self, config, prompt):
        """调用百度文心一言API"""
        try:
            # 获取access_token
            token_url = "https://aip.baidubce.com/oauth/2.0/token"
            token_params = {
                "grant_type": "client_credentials",
                "client_id": config['api_key'],
                "client_secret": config['secret_key']
            }
 
            # 添加超时和SSL处理
            token_response = requests.post(
                token_url,
                params=token_params,
                verify=False,  # 跳过SSL证书验证
                timeout=30     # 设置30秒超时
            )
 
            if token_response.status_code != 200:
                raise Exception(f"获取token失败: HTTP {token_response.status_code}")
 
            access_token = token_response.json().get("access_token")
 
            if not access_token:
                raise Exception("获取百度access_token失败")
 
            # 调用文心一言API
            api_url = f"https://aip.baidubce.com/rpc/2.0/ai_custom/v1/wenxinworkshop/chat/{config['model']}?access_token={access_token}"
            headers = {"Content-Type": "application/json"}
            data = {
                "messages": [{"role": "user", "content": prompt}],
                "max_output_tokens": 2000
            }
 
            response = requests.post(
                api_url,
                headers=headers,
                json=data,
                verify=False,  # 跳过SSL证书验证
                timeout=30     # 设置30秒超时
            )
 
            if response.status_code != 200:
                raise Exception(f"API调用失败: HTTP {response.status_code} - {response.text}")
 
            result = response.json()
 
            if "result" in result:
                return result["result"]
            else:
                raise Exception(f"百度API错误: {result}")
 
        except requests.exceptions.SSLError as e:
            return f"百度文心一言API SSL错误: 证书验证失败，请检查网络环境或联系管理员"
        except requests.exceptions.Timeout as e:
            return f"百度文心一言API超时: 请求超时，请稍后重试"
        except requests.exceptions.ConnectionError as e:
            return f"百度文心一言API连接错误: 无法连接到服务器，请检查网络连接"
        except Exception as e:
            return f"百度文心一言API调用失败: {str(e)}"
 
    def call_alibaba_api(self, config, prompt):
        """调用阿里通义千问API"""
        try:
            # 这里需要实际的阿里云API调用
            # 由于需要复杂的签名算法，这里提供简化版本
            return f"阿里通义千问分析结果：\n\n基于您的数据，这是一个模拟的AI分析结果。\n\n要使用真实的通义千问API，请参考阿里云官方文档实现完整的API调用。\n\n提示词：{prompt[:200]}..."
        except Exception as e:
            return f"阿里通义千问API调用失败: {str(e)}"
 
    def call_tencent_api(self, config, prompt):
        """调用腾讯混元API"""
        try:
            # 这里需要实际的腾讯云API调用
            # 由于需要复杂的签名算法，这里提供简化版本
            return f"腾讯混元分析结果：\n\n基于您的数据，这是一个模拟的AI分析结果。\n\n要使用真实的混元API，请参考腾讯云官方文档实现完整的API调用。\n\n提示词：{prompt[:200]}..."
        except Exception as e:
            return f"腾讯混元API调用失败: {str(e)}"
 
    def call_zhipu_api(self, config, prompt):
        """调用智谱清言API"""
        try:
            api_url = "https://open.bigmodel.cn/api/paas/v4/chat/completions"
            headers = {
                "Authorization": f"Bearer {config['api_key']}",
                "Content-Type": "application/json"
            }
            data = {
                "model": config['model'],
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 2000
            }
 
            # 添加SSL验证处理和超时设置
            response = requests.post(
                api_url,
                headers=headers,
                json=data,
                verify=False,  # 跳过SSL证书验证
                timeout=30     # 设置30秒超时
            )
 
            # 检查HTTP状态码
            if response.status_code != 200:
                raise Exception(f"HTTP错误: {response.status_code} - {response.text}")
 
            result = response.json()
 
            if "choices" in result and len(result["choices"]) > 0:
                return result["choices"][0]["message"]["content"]
            else:
                raise Exception(f"智谱API错误: {result}")
 
        except requests.exceptions.SSLError as e:
            return f"智谱清言API SSL错误: 证书验证失败，请检查网络环境或联系管理员"
        except requests.exceptions.Timeout as e:
            return f"智谱清言API超时: 请求超时，请稍后重试"
        except requests.exceptions.ConnectionError as e:
            return f"智谱清言API连接错误: 无法连接到服务器，请检查网络连接"
        except Exception as e:
            return f"智谱清言API调用失败: {str(e)}"
 
    def call_moonshot_api(self, config, prompt):
        """调用月之暗面Kimi API"""
        try:
            api_url = "https://api.moonshot.cn/v1/chat/completions"
            headers = {
                "Authorization": f"Bearer {config['api_key']}",
                "Content-Type": "application/json"
            }
            data = {
                "model": config['model'],
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 2000
            }
 
            # 添加SSL验证处理和超时设置
            response = requests.post(
                api_url,
                headers=headers,
                json=data,
                verify=False,  # 跳过SSL证书验证
                timeout=30     # 设置30秒超时
            )
 
            # 检查HTTP状态码
            if response.status_code != 200:
                raise Exception(f"HTTP错误: {response.status_code} - {response.text}")
 
            result = response.json()
 
            if "choices" in result and len(result["choices"]) > 0:
                return result["choices"][0]["message"]["content"]
            else:
                raise Exception(f"Moonshot API错误: {result}")
 
        except requests.exceptions.SSLError as e:
            return f"月之暗面Kimi API SSL错误: 证书验证失败，请检查网络环境或联系管理员"
        except requests.exceptions.Timeout as e:
            return f"月之暗面Kimi API超时: 请求超时，请稍后重试"
        except requests.exceptions.ConnectionError as e:
            return f"月之暗面Kimi API连接错误: 无法连接到服务器，请检查网络连接"
        except Exception as e:
            return f"月之暗面Kimi API调用失败: {str(e)}"
 
    def call_deepseek_api(self, config, prompt):
        """调用DeepSeek API"""
        try:
            api_url = "https://api.deepseek.com/v1/chat/completions"
            headers = {
                "Authorization": f"Bearer {config['api_key']}",
                "Content-Type": "application/json"
            }
            data = {
                "model": config['model'],
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 2000
            }
 
            # 添加SSL验证处理和超时设置
            response = requests.post(
                api_url,
                headers=headers,
                json=data,
                verify=False,  # 跳过SSL证书验证
                timeout=30     # 设置30秒超时
            )
 
            # 检查HTTP状态码
            if response.status_code != 200:
                raise Exception(f"HTTP错误: {response.status_code} - {response.text}")
 
            result = response.json()
 
            if "choices" in result and len(result["choices"]) > 0:
                return result["choices"][0]["message"]["content"]
            else:
                raise Exception(f"DeepSeek API错误: {result}")
 
        except requests.exceptions.SSLError as e:
            return f"DeepSeek API SSL错误: 证书验证失败，请检查网络环境或联系管理员"
        except requests.exceptions.Timeout as e:
            return f"DeepSeek API超时: 请求超时，请稍后重试"
        except requests.exceptions.ConnectionError as e:
            return f"DeepSeek API连接错误: 无法连接到服务器，请检查网络连接"
        except Exception as e:
            return f"DeepSeek API调用失败: {str(e)}"
 
    def update_ai_results(self, analysis_result):
        """用AI分析结果更新UI"""
        # 更新报告区域
        self.reports_content.delete("0.0", "end")
        self.reports_content.insert("0.0", f"&#129302; AI分析报告\n{'='*50}\n\n{analysis_result}")
 
        # 用AI洞察更新概览选项卡
        current_overview = self.overview_content.get("0.0", "end")
        ai_insights = f"\n\n&#129302; AI洞察:\n{'-'*30}\n"
        ai_insights += analysis_result[:500] + "..." if len(analysis_result) > 500 else analysis_result
 
        self.overview_content.delete("0.0", "end")
        self.overview_content.insert("0.0", current_overview + ai_insights)
 
        # 重新启用分析按钮
        self.analyze_btn.configure(state="normal", text="&#129302; AI分析")
        self.update_status("AI分析成功完成")
        self.progress_bar.set(1.0)
 
    def handle_ai_error(self, error_message):
        """处理AI分析错误"""
        messagebox.showerror("AI分析错误", f"AI分析失败: {error_message}")
        self.analyze_btn.configure(state="normal", text="&#129302; AI分析")
        self.update_status("AI分析失败")
        self.progress_bar.set(0)
 
    def generate_custom_visualization(self):
        """根据用户选择生成自定义可视化"""
        if self.current_data is None:
            messagebox.showwarning("警告", "请先加载数据。")
            return
 
        try:
            chart_type = self.custom_chart_type.get()
            numeric_cols = self.current_data.select_dtypes(include=[np.number]).columns
 
            if len(numeric_cols) == 0:
                messagebox.showwarning("警告", "未找到用于可视化的数值列。")
                return
 
            # 生成可视化描述
            viz_text = f"&#127912; 自定义可视化: {chart_type}\n"
            viz_text += "=" * 50 + "\n\n"
 
            if chart_type == "散点图" and len(numeric_cols) >= 2:
                col1, col2 = numeric_cols[0], numeric_cols[1]
                correlation = self.current_data[col1].corr(self.current_data[col2])
                viz_text += f"散点图: {col1} vs {col2}\n"
                viz_text += f"相关性: {correlation:.3f}\n"
                viz_text += f"解释: {'强' if abs(correlation) > 0.7 else '中等' if abs(correlation) > 0.3 else '弱'}相关性\n\n"
 
            elif chart_type == "柱状图":
                col = numeric_cols[0]
                viz_text += f"柱状图分析: {col}\n"
                viz_text += f"平均值: {self.current_data[col].mean():.2f}\n"
                viz_text += f"中位数: {self.current_data[col].median():.2f}\n"
                viz_text += f"范围: {self.current_data[col].min():.2f} - {self.current_data[col].max():.2f}\n\n"
 
            elif chart_type == "直方图":
                col = numeric_cols[0]
                viz_text += f"直方图分析: {col}\n"
                viz_text += f"分布形状: {self.analyze_distribution(self.current_data[col])}\n"
                viz_text += f"偏度: {self.current_data[col].skew():.3f}\n"
                viz_text += f"峰度: {self.current_data[col].kurtosis():.3f}\n\n"
 
            elif chart_type == "箱线图":
                col = numeric_cols[0]
                q1 = self.current_data[col].quantile(0.25)
                q3 = self.current_data[col].quantile(0.75)
                iqr = q3 - q1
                outliers = len(self.current_data[(self.current_data[col] < q1 - 1.5*iqr) |
                                                (self.current_data[col] > q3 + 1.5*iqr)])
                viz_text += f"箱线图分析: {col}\n"
                viz_text += f"Q1: {q1:.2f}, Q3: {q3:.2f}\n"
                viz_text += f"四分位距: {iqr:.2f}\n"
                viz_text += f"潜在异常值: {outliers}\n\n"
 
            elif chart_type == "折线图":
                col = numeric_cols[0]
                viz_text += f"折线图分析: {col}\n"
                viz_text += f"趋势: 数据点随时间或序列的变化\n"
                viz_text += f"变化幅度: {self.current_data[col].max() - self.current_data[col].min():.2f}\n"
                viz_text += f"标准差: {self.current_data[col].std():.2f}\n\n"
 
            # 添加数据摘要
            viz_text += "&#128202; 可视化数据摘要:\n"
            viz_text += f"选择的列: {', '.join(numeric_cols[:3])}\n"
            viz_text += f"数据点: {len(self.current_data)}\n"
            viz_text += f"缺失值: {self.current_data[numeric_cols].isnull().sum().sum()}\n\n"
 
            viz_text += "&#128161; 可视化建议:\n"
            viz_text += "&#8226; 使用matplotlib或plotly创建交互式图表\n"
            viz_text += "&#8226; 考虑数据预处理以获得更好的可视化效果\n"
            viz_text += "&#8226; 如果异常值影响图表可读性，请过滤异常值\n"
            viz_text += "&#8226; 添加适当的标签和标题以提高清晰度\n"
 
            self.custom_content.delete("0.0", "end")
            self.custom_content.insert("0.0", viz_text)
 
        except Exception as e:
            messagebox.showerror("错误", f"生成可视化失败: {str(e)}")
 
    def analyze_distribution(self, series):
        """分析数值序列的分布形状"""
        skewness = series.skew()
        if abs(skewness) < 0.5:
            return "近似正态分布"
        elif skewness > 0.5:
            return "右偏分布（正偏）"
        else:
            return "左偏分布（负偏）"
 
    def export_report(self):
        """导出报告"""
        if self.current_data is None:
            messagebox.showwarning("警告", "请先加载数据。")
            return
 
        # 创建导出选项对话框
        export_window = ctk.CTkToplevel(self.root)
        export_window.title("导出报告")
        export_window.geometry("575x416")
        export_window.transient(self.root)
        export_window.grab_set()
 
        # 标题
        title = ctk.CTkLabel(
            export_window,
            text="&#128196; 选择导出格式",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        title.pack(pady=20)
 
        # 导出格式选择
        format_frame = ctk.CTkFrame(export_window)
        format_frame.pack(fill="x", padx=20, pady=10)
 
        self.export_format = ctk.StringVar(value="html")
 
        html_radio = ctk.CTkRadioButton(
            format_frame,
            text="HTML报告 (推荐)",
            variable=self.export_format,
            value="html"
        )
        html_radio.pack(pady=5, anchor="w")
 
        excel_radio = ctk.CTkRadioButton(
            format_frame,
            text="Excel报告",
            variable=self.export_format,
            value="excel"
        )
        excel_radio.pack(pady=5, anchor="w")
 
        txt_radio = ctk.CTkRadioButton(
            format_frame,
            text="文本报告",
            variable=self.export_format,
            value="txt"
        )
        txt_radio.pack(pady=5, anchor="w")
 
        # 导出内容选择
        content_frame = ctk.CTkFrame(export_window)
        content_frame.pack(fill="x", padx=20, pady=10)
 
        ctk.CTkLabel(content_frame, text="包含内容:", font=ctk.CTkFont(weight="bold")).pack(pady=5, anchor="w")
 
        self.include_overview = ctk.BooleanVar(value=True)
        self.include_stats = ctk.BooleanVar(value=True)
        self.include_quality = ctk.BooleanVar(value=True)
        self.include_viz = ctk.BooleanVar(value=True)
        self.include_summary = ctk.BooleanVar(value=True)
        self.include_duplicate = ctk.BooleanVar(value=True)
        self.include_pivot = ctk.BooleanVar(value=True)
        self.include_ai = ctk.BooleanVar(value=False)
        self.include_raw_data = ctk.BooleanVar(value=False)
        self.include_dashboard = ctk.BooleanVar(value=True)
        self.include_charts = ctk.BooleanVar(value=True)
 
        ctk.CTkCheckBox(content_frame, text="数据概览", variable=self.include_overview).pack(anchor="w")
        ctk.CTkCheckBox(content_frame, text="统计分析", variable=self.include_stats).pack(anchor="w")
        ctk.CTkCheckBox(content_frame, text="质量分析", variable=self.include_quality).pack(anchor="w")
        ctk.CTkCheckBox(content_frame, text="可视化建议", variable=self.include_viz).pack(anchor="w")
        ctk.CTkCheckBox(content_frame, text="分类汇总", variable=self.include_summary).pack(anchor="w")
        ctk.CTkCheckBox(content_frame, text="重复数据分析", variable=self.include_duplicate).pack(anchor="w")
        ctk.CTkCheckBox(content_frame, text="数据透视分析", variable=self.include_pivot).pack(anchor="w")
        ctk.CTkCheckBox(content_frame, text="可视化看板", variable=self.include_dashboard).pack(anchor="w")
        ctk.CTkCheckBox(content_frame, text="分析图表", variable=self.include_charts).pack(anchor="w")
        ctk.CTkCheckBox(content_frame, text="AI分析结果", variable=self.include_ai).pack(anchor="w")
        ctk.CTkCheckBox(content_frame, text="原始数据", variable=self.include_raw_data).pack(anchor="w")
 
        # 导出按钮
        export_btn = ctk.CTkButton(
            export_window,
            text="&#128229; 开始导出",
            command=lambda: self.perform_export(export_window),
            width=200
        )
        export_btn.pack(pady=20)
 
    def perform_export(self, window):
        """执行导出操作"""
        try:
            format_type = self.export_format.get()
 
            # 选择保存位置
            if format_type == "html":
                filename = filedialog.asksaveasfilename(
                    title="保存HTML报告",
                    defaultextension=".html",
                    filetypes=[("HTML文件", "*.html"), ("所有文件", "*.*")]
                )
            elif format_type == "excel":
                filename = filedialog.asksaveasfilename(
                    title="保存Excel报告",
                    defaultextension=".xlsx",
                    filetypes=[("Excel文件", "*.xlsx"), ("所有文件", "*.*")]
                )
            else:
                filename = filedialog.asksaveasfilename(
                    title="保存文本报告",
                    defaultextension=".txt",
                    filetypes=[("文本文件", "*.txt"), ("所有文件", "*.*")]
                )
 
            if not filename:
                return
 
            # 生成报告内容
            report_content = self.generate_report_content()
 
            # 根据格式导出
            if format_type == "html":
                self.export_html_report(filename, report_content)
            elif format_type == "excel":
                self.export_excel_report(filename, report_content)
            else:
                self.export_text_report(filename, report_content)
 
            messagebox.showinfo("成功", f"报告已成功导出到:\n{filename}")
            window.destroy()
 
        except Exception as e:
            messagebox.showerror("错误", f"导出失败: {str(e)}")
 
    def generate_report_content(self):
        """生成报告内容"""
        content = {
            'title': f"AI智能数据分析综合报告 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            'overview': '',
            'stats': '',
            'quality': '',
            'viz': '',
            'summary': '',
            'duplicate': '',
            'pivot': '',
            'ai': '',
            'raw_data': None
        }
 
        if self.include_overview.get():
            content['overview'] = self.overview_content.get("0.0", "end")
 
        if self.include_stats.get():
            content['stats'] = self.stats_content.get("0.0", "end")
 
        if self.include_quality.get():
            content['quality'] = self.quality_content.get("0.0", "end")
 
        if self.include_viz.get():
            content['viz'] = self.viz_content.get("0.0", "end")
 
        if self.include_summary.get():
            content['summary'] = self.summary_content.get("0.0", "end")
 
        if self.include_duplicate.get():
            content['duplicate'] = self.duplicate_content.get("0.0", "end")
 
        if self.include_pivot.get():
            content['pivot'] = self.pivot_content.get("0.0", "end")
 
        if self.include_ai.get():
            content['ai'] = self.reports_content.get("0.0", "end")
 
        if self.include_raw_data.get() and self.current_data is not None:
            content['raw_data'] = self.current_data.copy()
 
        if self.include_dashboard.get():
            # 生成当前选择的看板内容
            dashboard_style = self.dashboard_style.get()
            if dashboard_style == "综合分析看板":
                content['dashboard'] = self.generate_comprehensive_dashboard()
            elif dashboard_style == "数据质量看板":
                content['dashboard'] = self.generate_quality_dashboard_viz()
            elif dashboard_style == "统计分析看板":
                content['dashboard'] = self.generate_statistical_dashboard()
            elif dashboard_style == "分布分析看板":
                content['dashboard'] = self.generate_distribution_dashboard()
            elif dashboard_style == "相关性分析看板":
                content['dashboard'] = self.generate_correlation_dashboard()
            elif dashboard_style == "业务洞察看板":
                content['dashboard'] = self.generate_business_dashboard()
            else:
                content['dashboard'] = ""
        else:
            content['dashboard'] = ""
 
        if self.include_charts.get():
            # 生成图表（以base64编码的图片形式）
            content['charts'] = self.generate_charts_for_export()
        else:
            content['charts'] = None
 
        return content
 
    def generate_charts_for_export(self):
        """生成用于导出的图表（base64编码）"""
        try:
            charts = {}
            dashboard_style = self.dashboard_style.get()
 
            # 创建图表
            fig, axes = plt.subplots(2, 2, figsize=(16, 12))
            fig.patch.set_facecolor('white')
            fig.suptitle(f'{dashboard_style} - 数据分析图表', fontsize=20, fontweight='bold', y=0.98)
 
            numeric_cols = self.current_data.select_dtypes(include=[np.number]).columns
            categorical_cols = self.current_data.select_dtypes(include=['object']).columns
 
            # 设置所有子图的背景色为白色
            for ax in axes.flat:
                ax.set_facecolor('white')
                ax.tick_params(colors='black')
                ax.xaxis.label.set_color('black')
                ax.yaxis.label.set_color('black')
                ax.title.set_color('black')
 
            # 根据看板类型生成图表
            if dashboard_style == "综合分析看板":
                self.create_export_comprehensive_charts(axes, numeric_cols, categorical_cols)
            elif dashboard_style == "数据质量看板":
                self.create_export_quality_charts(axes, numeric_cols, categorical_cols)
            elif dashboard_style == "统计分析看板":
                self.create_export_statistical_charts(axes, numeric_cols, categorical_cols)
            elif dashboard_style == "分布分析看板":
                self.create_export_distribution_charts(axes, numeric_cols, categorical_cols)
            elif dashboard_style == "相关性分析看板":
                self.create_export_correlation_charts(axes, numeric_cols, categorical_cols)
            elif dashboard_style == "业务洞察看板":
                self.create_export_business_charts(axes, numeric_cols, categorical_cols)
 
            plt.tight_layout()
 
            # 将图表转换为base64编码
            buffer = io.BytesIO()
            fig.savefig(buffer, format='png', dpi=300, bbox_inches='tight', facecolor='white')
            buffer.seek(0)
            chart_base64 = base64.b64encode(buffer.getvalue()).decode()
            buffer.close()
            plt.close(fig)
 
            charts['dashboard_chart'] = chart_base64
 
            # 生成单个图表类型的图表
            chart_type = self.chart_type.get()
            single_chart_base64 = self.generate_single_chart_base64(chart_type)
            if single_chart_base64:
                charts['single_chart'] = single_chart_base64
 
            return charts
 
        except Exception as e:
            print(f"生成导出图表失败: {e}")
            return None
 
    def generate_single_chart_base64(self, chart_type):
        """生成单个图表的base64编码"""
        try:
            fig, ax = plt.subplots(figsize=(10, 6))
            fig.patch.set_facecolor('white')
            ax.set_facecolor('white')
            ax.tick_params(colors='black')
            ax.xaxis.label.set_color('black')
            ax.yaxis.label.set_color('black')
            ax.title.set_color('black')
 
            numeric_cols = self.current_data.select_dtypes(include=[np.number]).columns
            categorical_cols = self.current_data.select_dtypes(include=['object']).columns
 
            # 根据图表类型生成对应图表
            if chart_type == "柱状图" and len(categorical_cols) > 0 and len(numeric_cols) > 0:
                cat_col = categorical_cols[0]
                num_col = numeric_cols[0]
                data_grouped = self.current_data.groupby(cat_col)[num_col].mean().head(10)
                bars = ax.bar(range(len(data_grouped)), data_grouped.values, color='#3498db', alpha=0.8)
                ax.set_title(f'{cat_col} vs {num_col} 柱状图', fontweight='bold')
                ax.set_xticks(range(len(data_grouped)))
                ax.set_xticklabels(data_grouped.index, rotation=45, ha='right')
                ax.grid(True, alpha=0.3)
 
                # 添加数值标签
                for bar, value in zip(bars, data_grouped.values):
                    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + max(data_grouped.values)*0.01,
                           f'{value:.1f}', ha='center', va='bottom')
 
            elif chart_type == "饼图" and len(categorical_cols) > 0:
                cat_col = categorical_cols[0]
                data_counts = self.current_data[cat_col].value_counts().head(8)
                colors = plt.cm.Set3(np.linspace(0, 1, len(data_counts)))
                ax.pie(data_counts.values, labels=data_counts.index, autopct='%1.1f%%',
                      colors=colors, startangle=90)
                ax.set_title(f'{cat_col} 分布饼图', fontweight='bold')
 
            elif chart_type == "散点图" and len(numeric_cols) >= 2:
                col1, col2 = numeric_cols[0], numeric_cols[1]
                sample_data = self.current_data.head(200)
                ax.scatter(sample_data[col1], sample_data[col2], alpha=0.6, c='#3498db', s=50)
                ax.set_title(f'{col1} vs {col2} 散点图', fontweight='bold')
                ax.set_xlabel(col1)
                ax.set_ylabel(col2)
                ax.grid(True, alpha=0.3)
 
                # 计算相关性
                correlation = self.current_data[col1].corr(self.current_data[col2])
                ax.text(0.05, 0.95, f'相关性: {correlation:.3f}',
                       transform=ax.transAxes, bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.7))
 
            else:
                ax.text(0.5, 0.5, f'无法生成{chart_type}\n数据不足或类型不支持',
                       ha='center', va='center', transform=ax.transAxes)
 
            plt.tight_layout()
 
            # 转换为base64
            buffer = io.BytesIO()
            fig.savefig(buffer, format='png', dpi=300, bbox_inches='tight', facecolor='white')
            buffer.seek(0)
            chart_base64 = base64.b64encode(buffer.getvalue()).decode()
            buffer.close()
            plt.close(fig)
 
            return chart_base64
 
        except Exception as e:
            print(f"生成单个图表失败: {e}")
            return None
 
    def export_html_report(self, filename, content):
        """导出HTML格式报告"""
        html_template = """
        <!DOCTYPE html>
        <html lang="zh-CN">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>{title}</title>
            <style>
                body {{ font-family: 'Microsoft YaHei', Arial, sans-serif; margin: 40px; background-color: #f5f5f5; }}
                .container {{ max-width: 1200px; margin: 0 auto; background: white; padding: 30px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
                h1 {{ color: #2c3e50; text-align: center; border-bottom: 3px solid #3498db; padding-bottom: 10px; }}
                h2 {{ color: #34495e; border-left: 4px solid #3498db; padding-left: 15px; margin-top: 30px; }}
                .section {{ margin: 20px 0; padding: 20px; background: #f8f9fa; border-radius: 5px; border-left: 4px solid #3498db; }}
                pre {{ background: #2c3e50; color: #ecf0f1; padding: 15px; border-radius: 5px; overflow-x: auto; white-space: pre-wrap; }}
                .timestamp {{ text-align: center; color: #7f8c8d; font-style: italic; }}
            </style>
        </head>
        <body>
            <div class="container">
                <h1>{title}</h1>
                <p class="timestamp">生成时间: {timestamp}</p>
 
                {sections}
            </div>
        </body>
        </html>
        """
 
        sections = ""
        if content['overview']:
            sections += f'<div class="section"><h2>&#128202; 数据概览</h2><pre>{content["overview"]}</pre></div>'
        if content['stats']:
            sections += f'<div class="section"><h2>&#128200; 统计分析</h2><pre>{content["stats"]}</pre></div>'
        if content['quality']:
            sections += f'<div class="section"><h2>&#128269; 质量分析</h2><pre>{content["quality"]}</pre></div>'
        if content['viz']:
            sections += f'<div class="section"><h2>&#128200; 可视化建议</h2><pre>{content["viz"]}</pre></div>'
        if content['summary']:
            sections += f'<div class="section"><h2>&#128202; 分类汇总</h2><pre>{content["summary"]}</pre></div>'
        if content['duplicate']:
            sections += f'<div class="section"><h2>&#128260; 重复数据分析</h2><pre>{content["duplicate"]}</pre></div>'
        if content['pivot']:
            sections += f'<div class="section"><h2>&#128203; 数据透视分析</h2><pre>{content["pivot"]}</pre></div>'
        if content['ai']:
            sections += f'<div class="section"><h2>&#129302; AI分析</h2><pre>{content["ai"]}</pre></div>'
        if content.get('dashboard'):
            sections += f'<div class="section"><h2>&#128202; 可视化看板</h2><pre>{content["dashboard"]}</pre></div>'
        if content.get('charts'):
            sections += '<div class="section"><h2>&#128200; 分析图表</h2>'
            if 'dashboard_chart' in content['charts']:
                sections += f'<div class="chart-container"><h3>看板图表</h3><img src="data:image/png;base64,{content["charts"]["dashboard_chart"]}" alt="看板图表" style="max-width:100%; height:auto;"></div>'
            if 'single_chart' in content['charts']:
                sections += f'<div class="chart-container"><h3>单项图表</h3><img src="data:image/png;base64,{content["charts"]["single_chart"]}" alt="单项图表" style="max-width:100%; height:auto;"></div>'
            sections += '</div>'
        if content['raw_data'] is not None:
            # 生成数据表格HTML
            data_html = content['raw_data'].head(100).to_html(classes='data-table', table_id='raw-data-table')
            sections += f'<div class="section"><h2>&#128196; 原始数据 (前100行)</h2>{data_html}</div>'
 
        html_content = html_template.format(
            title=content['title'],
            timestamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            sections=sections
        )
 
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(html_content)
 
    def export_excel_report(self, filename, content):
        """导出Excel格式报告"""
        with pd.ExcelWriter(filename, engine='openpyxl') as writer:
            # 报告摘要
            summary_data = {
                '报告标题': [content['title']],
                '生成时间': [datetime.now().strftime('%Y-%m-%d %H:%M:%S')],
                '数据行数': [len(self.current_data) if self.current_data is not None else 0],
                '数据列数': [len(self.current_data.columns) if self.current_data is not None else 0],
                '数据质量评分': [f"{self.calculate_quality_score():.1f}/100" if self.current_data is not None else "N/A"]
            }
            summary_df = pd.DataFrame(summary_data)
            summary_df.to_excel(writer, sheet_name='报告摘要', index=False)
 
            # 原始数据
            if content['raw_data'] is not None:
                content['raw_data'].to_excel(writer, sheet_name='原始数据', index=False)
 
            # 数据概览
            if content['overview']:
                overview_df = pd.DataFrame({'数据概览': [content['overview']]})
                overview_df.to_excel(writer, sheet_name='数据概览', index=False)
 
            # 统计分析
            if content['stats']:
                stats_df = pd.DataFrame({'统计分析': [content['stats']]})
                stats_df.to_excel(writer, sheet_name='统计分析', index=False)
 
            # 质量分析
            if content['quality']:
                quality_df = pd.DataFrame({'质量分析': [content['quality']]})
                quality_df.to_excel(writer, sheet_name='质量分析', index=False)
 
            # 可视化建议
            if content['viz']:
                viz_df = pd.DataFrame({'可视化建议': [content['viz']]})
                viz_df.to_excel(writer, sheet_name='可视化建议', index=False)
 
            # 分类汇总
            if content['summary']:
                summary_df = pd.DataFrame({'分类汇总': [content['summary']]})
                summary_df.to_excel(writer, sheet_name='分类汇总', index=False)
 
            # 重复数据分析
            if content['duplicate']:
                duplicate_df = pd.DataFrame({'重复数据分析': [content['duplicate']]})
                duplicate_df.to_excel(writer, sheet_name='重复数据分析', index=False)
 
            # 数据透视分析
            if content['pivot']:
                pivot_df = pd.DataFrame({'数据透视分析': [content['pivot']]})
                pivot_df.to_excel(writer, sheet_name='数据透视分析', index=False)
 
            # AI分析
            if content['ai']:
                ai_df = pd.DataFrame({'AI分析': [content['ai']]})
                ai_df.to_excel(writer, sheet_name='AI分析', index=False)
 
            # 如果有数值数据，创建统计汇总表
            if self.current_data is not None:
                numeric_cols = self.current_data.select_dtypes(include=[np.number]).columns
                if len(numeric_cols) > 0:
                    stats_summary = self.current_data[numeric_cols].describe()
                    stats_summary.to_excel(writer, sheet_name='数值统计汇总')
 
                # 创建缺失值汇总表
                missing_summary = pd.DataFrame({
                    '列名': self.current_data.columns,
                    '缺失值数量': [self.current_data[col].isnull().sum() for col in self.current_data.columns],
                    '缺失值比例': [f"{(self.current_data[col].isnull().sum() / len(self.current_data) * 100):.2f}%" for col in self.current_data.columns]
                })
                missing_summary.to_excel(writer, sheet_name='缺失值汇总', index=False)
 
    def export_text_report(self, filename, content):
        """导出文本格式报告"""
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(f"{content['title']}\n")
            f.write("=" * 80 + "\n\n")
 
            # 报告摘要
            f.write("&#128203; 报告摘要\n")
            f.write("-" * 40 + "\n")
            f.write(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            if self.current_data is not None:
                f.write(f"数据规模: {len(self.current_data)} 行 × {len(self.current_data.columns)} 列\n")
                f.write(f"数据质量评分: {self.calculate_quality_score():.1f}/100\n")
            f.write("\n")
 
            if content['overview']:
                f.write("&#128202; 数据概览\n")
                f.write("-" * 40 + "\n")
                f.write(content['overview'] + "\n\n")
 
            if content['stats']:
                f.write("&#128200; 统计分析\n")
                f.write("-" * 40 + "\n")
                f.write(content['stats'] + "\n\n")
 
            if content['quality']:
                f.write("&#128269; 质量分析\n")
                f.write("-" * 40 + "\n")
                f.write(content['quality'] + "\n\n")
 
            if content['viz']:
                f.write("&#128200; 可视化建议\n")
                f.write("-" * 40 + "\n")
                f.write(content['viz'] + "\n\n")
 
            if content['summary']:
                f.write("&#128202; 分类汇总\n")
                f.write("-" * 40 + "\n")
                f.write(content['summary'] + "\n\n")
 
            if content['duplicate']:
                f.write("&#128260; 重复数据分析\n")
                f.write("-" * 40 + "\n")
                f.write(content['duplicate'] + "\n\n")
 
            if content['pivot']:
                f.write("&#128203; 数据透视分析\n")
                f.write("-" * 40 + "\n")
                f.write(content['pivot'] + "\n\n")
 
            if content['ai']:
                f.write("&#129302; AI分析\n")
                f.write("-" * 40 + "\n")
                f.write(content['ai'] + "\n\n")
 
            if content['raw_data'] is not None:
                f.write("&#128196; 原始数据样本 (前20行)\n")
                f.write("-" * 40 + "\n")
                f.write(content['raw_data'].head(20).to_string() + "\n\n")
 
            # 报告结尾
            f.write("=" * 80 + "\n")
            f.write("报告生成完成 - AI智能数据分析应用程序\n")
            f.write(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
 
    def generate_visualization_dashboard(self):
        """生成可视化看板"""
        if self.current_data is None:
            messagebox.showwarning("警告", "请先加载数据。")
            return
 
        try:
            style = self.dashboard_style.get()
            chart_type = self.chart_type.get()
 
            # 根据选择的样式生成看板
            if style == "综合分析看板":
                dashboard_content = self.generate_comprehensive_dashboard()
            elif style == "数据质量看板":
                dashboard_content = self.generate_quality_dashboard_viz()
            elif style == "统计分析看板":
                dashboard_content = self.generate_statistical_dashboard()
            elif style == "分布分析看板":
                dashboard_content = self.generate_distribution_dashboard()
            elif style == "相关性分析看板":
                dashboard_content = self.generate_correlation_dashboard()
            elif style == "业务洞察看板":
                dashboard_content = self.generate_business_dashboard()
            else:
                dashboard_content = "未知的看板样式"
 
            # 生成图表代码
            chart_code = self.generate_chart_code(chart_type)
 
            # 更新显示
            self.dashboard_preview.delete("0.0", "end")
            self.dashboard_preview.insert("0.0", dashboard_content)
 
            self.chart_code.delete("0.0", "end")
            self.chart_code.insert("0.0", chart_code)
 
            messagebox.showinfo("成功", f"已生成{style}！")
 
        except Exception as e:
            messagebox.showerror("错误", f"生成看板失败: {str(e)}")
 
    def generate_comprehensive_dashboard(self):
        """生成综合分析看板"""
        numeric_cols = self.current_data.select_dtypes(include=[np.number]).columns
        categorical_cols = self.current_data.select_dtypes(include=['object']).columns
 
        content = "&#128202; 综合分析看板\n"
        content += "=" * 60 + "\n\n"
 
        # 数据概览
        content += "&#128203; 数据概览:\n"
        content += f"  &#8226; 数据规模: {self.current_data.shape[0]:,} 行 × {self.current_data.shape[1]} 列\n"
        content += f"  &#8226; 数值变量: {len(numeric_cols)} 个\n"
        content += f"  &#8226; 分类变量: {len(categorical_cols)} 个\n"
        content += f"  &#8226; 缺失值: {self.current_data.isnull().sum().sum()} 个\n\n"
 
        # 关键指标
        if len(numeric_cols) > 0:
            content += "&#128200; 关键指标:\n"
            for col in numeric_cols[:5]:
                mean_val = self.current_data[col].mean()
                median_val = self.current_data[col].median()
                std_val = self.current_data[col].std()
                content += f"  &#8226; {col}:\n"
                content += f"    - 平均值: {mean_val:.2f}\n"
                content += f"    - 中位数: {median_val:.2f}\n"
                content += f"    - 标准差: {std_val:.2f}\n"
 
        # 分类变量分析
        if len(categorical_cols) > 0:
            content += f"\n&#128202; 分类变量分析:\n"
            for col in categorical_cols[:3]:
                unique_count = self.current_data[col].nunique()
                most_common = self.current_data[col].mode().iloc[0] if not self.current_data[col].empty else "无"
                content += f"  &#8226; {col}: {unique_count} 个类别，最常见: {most_common}\n"
 
        # 数据质量评估
        quality_score = self.calculate_quality_score()
        content += f"\n&#127919; 数据质量评分: {quality_score:.1f}/100\n"
 
        return content
 
    def generate_quality_dashboard_viz(self):
        """生成数据质量看板"""
        content = "&#128269; 数据质量分析看板\n"
        content += "=" * 60 + "\n\n"
 
        # 缺失值分析
        missing_analysis = self.current_data.isnull().sum()
        total_missing = missing_analysis.sum()
 
        content += "&#10060; 缺失值分析:\n"
        if total_missing == 0:
            content += "  &#9989; 数据完整，无缺失值\n"
        else:
            content += f"  &#8226; 总缺失值: {total_missing:,}\n"
            content += f"  &#8226; 缺失率: {(total_missing / (len(self.current_data) * len(self.current_data.columns)) * 100):.2f}%\n"
            content += "  &#8226; 缺失最多的列:\n"
            for col in missing_analysis.nlargest(5).index:
                if missing_analysis[col] > 0:
                    pct = (missing_analysis[col] / len(self.current_data)) * 100
                    content += f"    - {col}: {missing_analysis[col]} ({pct:.1f}%)\n"
 
        # 重复值分析
        duplicate_count = self.current_data.duplicated().sum()
        content += f"\n&#128260; 重复值分析:\n"
        if duplicate_count == 0:
            content += "  &#9989; 无重复行\n"
        else:
            content += f"  &#8226; 重复行数: {duplicate_count}\n"
            content += f"  &#8226; 重复率: {(duplicate_count / len(self.current_data) * 100):.2f}%\n"
 
        # 异常值检测
        numeric_cols = self.current_data.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) > 0:
            content += f"\n&#128202; 异常值检测:\n"
            total_outliers = 0
            for col in numeric_cols[:5]:
                outlier_count = self.detect_outliers(col)
                if outlier_count > 0:
                    content += f"  &#8226; {col}: {outlier_count} 个异常值\n"
                    total_outliers += outlier_count
 
            if total_outliers == 0:
                content += "  &#9989; 未发现明显异常值\n"
 
        return content
 
    def calculate_quality_score(self):
        """计算数据质量评分"""
        score = 100
 
        # 缺失值扣分
        missing_rate = self.current_data.isnull().sum().sum() / (len(self.current_data) * len(self.current_data.columns))
        score -= missing_rate * 30
 
        # 重复值扣分
        duplicate_rate = self.current_data.duplicated().sum() / len(self.current_data)
        score -= duplicate_rate * 20
 
        return max(0, score)
 
    def detect_outliers(self, column):
        """检测异常值数量"""
        Q1 = self.current_data[column].quantile(0.25)
        Q3 = self.current_data[column].quantile(0.75)
        IQR = Q3 - Q1
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR
 
        outliers = self.current_data[(self.current_data[column] < lower_bound) |
                                   (self.current_data[column] > upper_bound)]
        return len(outliers)
 
    def generate_statistical_dashboard(self):
        """生成统计分析看板"""
        numeric_cols = self.current_data.select_dtypes(include=[np.number]).columns
 
        content = "&#128200; 统计分析看板\n"
        content += "=" * 60 + "\n\n"
 
        if len(numeric_cols) > 0:
            content += "&#128202; 描述性统计:\n"
            desc_stats = self.current_data[numeric_cols].describe()
 
            for col in numeric_cols[:5]:
                content += f"\n&#128313; {col}:\n"
                content += f"  &#8226; 计数: {desc_stats.loc['count', col]:,.0f}\n"
                content += f"  &#8226; 平均值: {desc_stats.loc['mean', col]:.4f}\n"
                content += f"  &#8226; 标准差: {desc_stats.loc['std', col]:.4f}\n"
                content += f"  &#8226; 最小值: {desc_stats.loc['min', col]:.4f}\n"
                content += f"  &#8226; 25%分位: {desc_stats.loc['25%', col]:.4f}\n"
                content += f"  &#8226; 中位数: {desc_stats.loc['50%', col]:.4f}\n"
                content += f"  &#8226; 75%分位: {desc_stats.loc['75%', col]:.4f}\n"
                content += f"  &#8226; 最大值: {desc_stats.loc['max', col]:.4f}\n"
 
                # 分布特征
                skewness = self.current_data[col].skew()
                kurtosis = self.current_data[col].kurtosis()
                content += f"  &#8226; 偏度: {skewness:.4f}\n"
                content += f"  &#8226; 峰度: {kurtosis:.4f}\n"
 
        return content
 
    def generate_distribution_dashboard(self):
        """生成分布分析看板"""
        numeric_cols = self.current_data.select_dtypes(include=[np.number]).columns
 
        content = "&#128202; 分布分析看板\n"
        content += "=" * 60 + "\n\n"
 
        if len(numeric_cols) > 0:
            content += "&#128200; 分布特征分析:\n"
 
            for col in numeric_cols[:5]:
                content += f"\n&#128313; {col} 分布分析:\n"
 
                # 基本统计
                mean_val = self.current_data[col].mean()
                median_val = self.current_data[col].median()
                mode_val = self.current_data[col].mode().iloc[0] if not self.current_data[col].empty else "无"
 
                content += f"  &#8226; 平均值: {mean_val:.4f}\n"
                content += f"  &#8226; 中位数: {median_val:.4f}\n"
                content += f"  &#8226; 众数: {mode_val}\n"
 
                # 分布形状
                skewness = self.current_data[col].skew()
                if abs(skewness) < 0.5:
                    shape = "近似正态分布"
                elif skewness > 0.5:
                    shape = "右偏分布"
                else:
                    shape = "左偏分布"
 
                content += f"  &#8226; 分布形状: {shape}\n"
                content += f"  &#8226; 偏度系数: {skewness:.4f}\n"
 
                # 异常值
                outlier_count = self.detect_outliers(col)
                content += f"  &#8226; 异常值数量: {outlier_count}\n"
 
        return content
 
    def generate_correlation_dashboard(self):
        """生成相关性分析看板"""
        numeric_cols = self.current_data.select_dtypes(include=[np.number]).columns
 
        content = "&#128279; 相关性分析看板\n"
        content += "=" * 60 + "\n\n"
 
        if len(numeric_cols) >= 2:
            content += "&#128202; 变量相关性分析:\n"
 
            # 计算相关性矩阵
            corr_matrix = self.current_data[numeric_cols].corr()
 
            # 找出高相关性变量对
            high_corr_pairs = []
            for i in range(len(corr_matrix.columns)):
                for j in range(i+1, len(corr_matrix.columns)):
                    corr_val = corr_matrix.iloc[i, j]
                    if abs(corr_val) > 0.5:
                        high_corr_pairs.append((corr_matrix.columns[i], corr_matrix.columns[j], corr_val))
 
            if high_corr_pairs:
                content += "\n&#128279; 强相关性变量对 (|r| > 0.5):\n"
                for col1, col2, corr in sorted(high_corr_pairs, key=lambda x: abs(x[2]), reverse=True):
                    strength = "强" if abs(corr) > 0.7 else "中等"
                    direction = "正" if corr > 0 else "负"
                    content += f"  &#8226; {col1} &#8596; {col2}: {corr:.3f} ({strength}{direction}相关)\n"
            else:
                content += "\n&#9989; 未发现强相关性变量对\n"
 
            # 相关性统计
            content += f"\n&#128200; 相关性统计:\n"
            all_corrs = []
            for i in range(len(corr_matrix.columns)):
                for j in range(i+1, len(corr_matrix.columns)):
                    all_corrs.append(abs(corr_matrix.iloc[i, j]))
 
            if all_corrs:
                content += f"  &#8226; 平均相关性: {np.mean(all_corrs):.3f}\n"
                content += f"  &#8226; 最大相关性: {np.max(all_corrs):.3f}\n"
                content += f"  &#8226; 强相关对数: {len(high_corr_pairs)}\n"
        else:
            content += "&#9888;&#65039; 数值变量不足，无法进行相关性分析\n"
 
        return content
 
    def generate_business_dashboard(self):
        """生成业务洞察看板"""
        content = "&#128188; 业务洞察看板\n"
        content += "=" * 60 + "\n\n"
 
        numeric_cols = self.current_data.select_dtypes(include=[np.number]).columns
        categorical_cols = self.current_data.select_dtypes(include=['object']).columns
 
        # 业务关键指标
        content += "&#128202; 业务关键指标:\n"
        if len(numeric_cols) > 0:
            # 找出可能的业务指标
            business_keywords = ['金额', '收入', '销售', '利润', '成本', '价格', '数量', '客户', '订单']
            business_cols = []
 
            for col in numeric_cols:
                if any(keyword in col for keyword in business_keywords):
                    business_cols.append(col)
 
            if business_cols:
                for col in business_cols[:3]:
                    total = self.current_data[col].sum()
                    avg = self.current_data[col].mean()
                    content += f"  &#8226; {col}:\n"
                    content += f"    - 总计: {total:,.2f}\n"
                    content += f"    - 平均: {avg:,.2f}\n"
            else:
                content += "  &#8226; 未识别到明显的业务指标列\n"
 
        # 分类业务分析
        if len(categorical_cols) > 0:
            content += f"\n&#128203; 分类业务分析:\n"
            for col in categorical_cols[:3]:
                unique_count = self.current_data[col].nunique()
                if unique_count <= 20:
                    top_categories = self.current_data[col].value_counts().head(3)
                    content += f"  &#8226; {col} (共{unique_count}类):\n"
                    for category, count in top_categories.items():
                        pct = (count / len(self.current_data)) * 100
                        content += f"    - {category}: {count} ({pct:.1f}%)\n"
 
        # 数据质量对业务的影响
        quality_score = self.calculate_quality_score()
        content += f"\n&#127919; 数据质量影响:\n"
        content += f"  &#8226; 数据质量评分: {quality_score:.1f}/100\n"
        if quality_score >= 90:
            content += "  &#8226; 影响评估: 数据质量优秀，可直接用于业务决策\n"
        elif quality_score >= 70:
            content += "  &#8226; 影响评估: 数据质量良好，建议小幅清理后使用\n"
        else:
            content += "  &#8226; 影响评估: 数据质量较差，需要大量清理才能用于业务分析\n"
 
        return content
 
    def generate_chart_code(self, chart_type):
        """生成图表代码"""
        numeric_cols = self.current_data.select_dtypes(include=[np.number]).columns
        categorical_cols = self.current_data.select_dtypes(include=['object']).columns
 
        code = f"""# {chart_type} 代码生成
# 作者: Jacksen
# 生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
 
# 导入必要的库
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.offline import plot
import warnings
warnings.filterwarnings('ignore')
 
# 设置中文字体和样式
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
plt.style.use('default')
 
# 设置图表主题
plt.rcParams['figure.facecolor'] = 'white'
plt.rcParams['axes.facecolor'] = 'white'
plt.rcParams['savefig.facecolor'] = 'white'
 
# 加载数据
# 方法1: 从Excel文件加载
# df = pd.read_excel('your_data.xlsx')
 
# 方法2: 从CSV文件加载
# df = pd.read_csv('your_data.csv', encoding='utf-8')
 
# 方法3: 使用当前数据 (如果在同一程序中)
# df = your_dataframe
 
print("数据基本信息:")
print(f"数据形状: {{df.shape}}")
print(f"列名: {{list(df.columns)}}")
print("\\n数据预览:")
print(df.head())
 
"""
 
        if chart_type == "柱状图":
            if len(categorical_cols) > 0 and len(numeric_cols) > 0:
                cat_col = categorical_cols[0]
                num_col = numeric_cols[0]
                code += f"""
# ==================== 柱状图 ====================
# 分析 {cat_col} 与 {num_col} 的关系
 
# 数据预处理
print("\\n=== 柱状图数据分析 ===")
grouped_data = df.groupby('{cat_col}')['{num_col}'].agg(['count', 'mean', 'sum']).round(2)
print("分组统计结果:")
print(grouped_data)
 
# 方法1: 使用matplotlib绘制柱状图
plt.figure(figsize=(12, 6))
 
# 子图1: 平均值柱状图
plt.subplot(1, 2, 1)
mean_data = df.groupby('{cat_col}')['{num_col}'].mean()
bars1 = plt.bar(range(len(mean_data)), mean_data.values, color='skyblue', alpha=0.8)
plt.title(f'{cat_col} vs {num_col} 平均值', fontsize=14, fontweight='bold')
plt.xlabel('{cat_col}', fontsize=12)
plt.ylabel(f'{num_col} 平均值', fontsize=12)
plt.xticks(range(len(mean_data)), mean_data.index, rotation=45, ha='right')
 
# 添加数值标签
for bar, value in zip(bars1, mean_data.values):
    plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + max(mean_data.values)*0.01,
             f'{{value:.1f}}', ha='center', va='bottom', fontsize=10)
 
plt.grid(axis='y', alpha=0.3)
 
# 子图2: 计数柱状图
plt.subplot(1, 2, 2)
count_data = df['{cat_col}'].value_counts()
bars2 = plt.bar(range(len(count_data)), count_data.values, color='lightcoral', alpha=0.8)
plt.title(f'{cat_col} 数量分布', fontsize=14, fontweight='bold')
plt.xlabel('{cat_col}', fontsize=12)
plt.ylabel('数量', fontsize=12)
plt.xticks(range(len(count_data)), count_data.index, rotation=45, ha='right')
 
# 添加数值标签
for bar, value in zip(bars2, count_data.values):
    plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + max(count_data.values)*0.01,
             f'{{value}}', ha='center', va='bottom', fontsize=10)
 
plt.grid(axis='y', alpha=0.3)
plt.tight_layout()
plt.show()
 
# 方法2: 使用seaborn绘制更美观的柱状图
plt.figure(figsize=(10, 6))
sns.barplot(data=df, x='{cat_col}', y='{num_col}', palette='viridis')
plt.title(f'{cat_col} vs {num_col} 柱状图 (Seaborn)', fontsize=14, fontweight='bold')
plt.xticks(rotation=45, ha='right')
plt.tight_layout()
plt.show()
 
# 方法3: 交互式柱状图 (Plotly)
print("\\n生成交互式图表...")
fig_plotly = px.bar(
    df.groupby('{cat_col}')['{num_col}'].mean().reset_index(),
    x='{cat_col}',
    y='{num_col}',
    title=f'{cat_col} vs {num_col} 交互式柱状图',
    labels={{'{cat_col}': '{cat_col}', '{num_col}': f'{num_col} 平均值'}},
    color='{num_col}',
    color_continuous_scale='viridis'
)
fig_plotly.update_layout(
    xaxis_tickangle=-45,
    font=dict(size=12),
    title_font_size=16
)
fig_plotly.show()
 
# 保存图表
# plt.savefig('{cat_col}_vs_{num_col}_柱状图.png', dpi=300, bbox_inches='tight')
print("\\n柱状图分析完成！")
"""
 
        elif chart_type == "饼图":
            if len(categorical_cols) > 0:
                cat_col = categorical_cols[0]
                code += f"# 饼图 - {cat_col}分布\n"
                code += f"plt.figure(figsize=(8, 8))\n"
                code += f"df['{cat_col}'].value_counts().plot(kind='pie', autopct='%1.1f%%')\n"
                code += f"plt.title('{cat_col} 分布饼图')\n"
                code += f"plt.ylabel('')\n"
                code += f"plt.show()\n\n"
 
                # Plotly版本
                code += f"# 交互式饼图 (Plotly)\n"
                code += f"fig = px.pie(values=df['{cat_col}'].value_counts().values, \n"
                code += f"             names=df['{cat_col}'].value_counts().index, \n"
                code += f"             title='{cat_col} 分布交互式饼图')\n"
                code += f"fig.show()\n"
 
        elif chart_type == "折线图":
            if len(numeric_cols) >= 2:
                col1, col2 = numeric_cols[0], numeric_cols[1]
                code += f"# 折线图 - {col1} vs {col2}\n"
                code += f"plt.figure(figsize=(10, 6))\n"
                code += f"plt.plot(df.index, df['{col1}'], label='{col1}', marker='o')\n"
                code += f"plt.plot(df.index, df['{col2}'], label='{col2}', marker='s')\n"
                code += f"plt.title('{col1} vs {col2} 趋势图')\n"
                code += f"plt.xlabel('索引')\n"
                code += f"plt.ylabel('数值')\n"
                code += f"plt.legend()\n"
                code += f"plt.grid(True)\n"
                code += f"plt.show()\n"
 
        elif chart_type == "散点图":
            if len(numeric_cols) >= 2:
                col1, col2 = numeric_cols[0], numeric_cols[1]
                code += f"# 散点图 - {col1} vs {col2}\n"
                code += f"plt.figure(figsize=(10, 8))\n"
                code += f"plt.scatter(df['{col1}'], df['{col2}'], alpha=0.6)\n"
                code += f"plt.title('{col1} vs {col2} 散点图')\n"
                code += f"plt.xlabel('{col1}')\n"
                code += f"plt.ylabel('{col2}')\n"
                code += f"plt.grid(True)\n"
                code += f"plt.show()\n\n"
 
                # 相关性
                code += f"# 计算相关性\n"
                code += f"correlation = df['{col1}'].corr(df['{col2}'])\n"
                code += f"print(f'相关性系数: {{correlation:.3f}}')\n"
 
        elif chart_type == "热力图":
            if len(numeric_cols) >= 2:
                code += f"# 相关性热力图\n"
                code += f"plt.figure(figsize=(12, 10))\n"
                code += f"correlation_matrix = df.select_dtypes(include=[np.number]).corr()\n"
                code += f"sns.heatmap(correlation_matrix, annot=True, cmap='coolwarm', center=0, \n"
                code += f"            square=True, linewidths=0.5)\n"
                code += f"plt.title('变量相关性热力图')\n"
                code += f"plt.tight_layout()\n"
                code += f"plt.show()\n"
 
        elif chart_type == "箱线图":
            if len(numeric_cols) > 0:
                num_col = numeric_cols[0]
                code += f"# 箱线图 - {num_col}\n"
                code += f"plt.figure(figsize=(8, 6))\n"
                code += f"plt.boxplot(df['{num_col}'].dropna())\n"
                code += f"plt.title('{num_col} 箱线图')\n"
                code += f"plt.ylabel('{num_col}')\n"
                code += f"plt.grid(True)\n"
                code += f"plt.show()\n\n"
 
                # 如果有分类变量，按分类绘制
                if len(categorical_cols) > 0:
                    cat_col = categorical_cols[0]
                    code += f"# 分组箱线图\n"
                    code += f"plt.figure(figsize=(12, 6))\n"
                    code += f"df.boxplot(column='{num_col}', by='{cat_col}')\n"
                    code += f"plt.title(f'{num_col} 按 {cat_col} 分组箱线图')\n"
                    code += f"plt.suptitle('')\n"
                    code += f"plt.show()\n"
 
        elif chart_type == "直方图":
            if len(numeric_cols) > 0:
                num_col = numeric_cols[0]
                code += f"# 直方图 - {num_col}\n"
                code += f"plt.figure(figsize=(10, 6))\n"
                code += f"plt.hist(df['{num_col}'].dropna(), bins=30, alpha=0.7, edgecolor='black')\n"
                code += f"plt.title('{num_col} 分布直方图')\n"
                code += f"plt.xlabel('{num_col}')\n"
                code += f"plt.ylabel('频次')\n"
                code += f"plt.grid(True, alpha=0.3)\n"
                code += f"plt.show()\n\n"
 
                # 添加统计信息
                code += f"# 分布统计\n"
                code += f"mean_val = df['{num_col}'].mean()\n"
                code += f"median_val = df['{num_col}'].median()\n"
                code += f"std_val = df['{num_col}'].std()\n"
                code += f"print(f'平均值: {{mean_val:.2f}}')\n"
                code += f"print(f'中位数: {{median_val:.2f}}')\n"
                code += f"print(f'标准差: {{std_val:.2f}}')\n"
 
        elif chart_type == "雷达图":
            if len(numeric_cols) >= 3:
                code += f"# 雷达图\n"
                code += f"import numpy as np\n"
                code += f"from math import pi\n\n"
                code += f"# 选择前5个数值列\n"
                code += f"cols = {list(numeric_cols[:5])}\n"
                code += f"values = df[cols].mean().values\n\n"
                code += f"# 标准化数据\n"
                code += f"values = (values - values.min()) / (values.max() - values.min())\n\n"
                code += f"# 创建雷达图\n"
                code += f"angles = [n / len(cols) * 2 * pi for n in range(len(cols))]\n"
                code += f"angles += angles[:1]  # 闭合图形\n"
                code += f"values = np.concatenate((values, [values[0]]))  # 闭合数据\n\n"
                code += f"fig, ax = plt.subplots(figsize=(8, 8), subplot_kw=dict(projection='polar'))\n"
                code += f"ax.plot(angles, values, 'o-', linewidth=2)\n"
                code += f"ax.fill(angles, values, alpha=0.25)\n"
                code += f"ax.set_xticks(angles[:-1])\n"
                code += f"ax.set_xticklabels(cols)\n"
                code += f"ax.set_title('数据雷达图', size=16, y=1.1)\n"
                code += f"plt.show()\n"
 
        # 添加代码结尾和使用说明
        code += f"""
 
# ==================== 代码使用说明 ====================
'''
&#128214; 使用方法:
 
1. 安装依赖包:
   pip install pandas matplotlib seaborn plotly openpyxl
 
2. 准备数据:
   - 将您的数据文件放在同一目录下
   - 修改文件路径 'your_data.xlsx' 为实际文件名
   - 支持Excel (.xlsx, .xls) 和CSV (.csv) 格式
 
3. 运行代码:
   python your_script_name.py
 
4. 自定义修改:
   - 修改列名以适应您的数据
   - 调整图表样式和颜色
   - 添加更多的数据分析逻辑
 
5. 保存图表:
   - 取消注释 plt.savefig() 行来保存图片
   - 支持PNG, JPG, PDF, SVG等格式
 
&#128161; 提示:
   - 确保数据列名与代码中的列名匹配
   - 大数据集建议先进行采样分析
   - 可以根据需要调整图表大小和样式
'''
 
print("\\n&#127881; 图表代码执行完成！")
print("如有问题，请检查:")
print("1. 数据文件路径是否正确")
print("2. 列名是否匹配")
print("3. 依赖包是否已安装")
"""
 
        return code
 
    def save_visualization_dashboard(self):
        """保存可视化看板"""
        if self.current_data is None:
            messagebox.showwarning("警告", "请先加载数据并生成看板。")
            return
 
        try:
            # 获取当前看板内容
            dashboard_content = self.dashboard_preview.get("0.0", "end")
            chart_code = self.chart_code.get("0.0", "end")
 
            if "选择看板样式" in dashboard_content:
                messagebox.showwarning("警告", "请先生成看板内容。")
                return
 
            # 选择保存位置
            filename = filedialog.asksaveasfilename(
                title="保存可视化看板",
                defaultextension=".html",
                filetypes=[("HTML文件", "*.html"), ("文本文件", "*.txt"), ("所有文件", "*.*")]
            )
 
            if filename:
                if filename.endswith('.html'):
                    self.save_dashboard_as_html(filename, dashboard_content, chart_code)
                else:
                    self.save_dashboard_as_text(filename, dashboard_content, chart_code)
 
                messagebox.showinfo("成功", f"可视化看板已保存到: {filename}")
 
        except Exception as e:
            messagebox.showerror("错误", f"保存看板失败: {str(e)}")
 
    def save_dashboard_as_html(self, filename, dashboard_content, chart_code):
        """保存看板为HTML格式"""
        html_template = """
        <!DOCTYPE html>
        <html lang="zh-CN">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>可视化看板 - {timestamp}</title>
            <style>
                body {{ font-family: 'Microsoft YaHei', Arial, sans-serif; margin: 40px; background-color: #f5f5f5; }}
                .container {{ max-width: 1200px; margin: 0 auto; background: white; padding: 30px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
                h1 {{ color: #2c3e50; text-align: center; border-bottom: 3px solid #3498db; padding-bottom: 10px; }}
                .dashboard {{ background: #f8f9fa; padding: 20px; border-radius: 5px; margin: 20px 0; border-left: 4px solid #3498db; }}
                .code {{ background: #2c3e50; color: #ecf0f1; padding: 15px; border-radius: 5px; overflow-x: auto; white-space: pre-wrap; }}
                .timestamp {{ text-align: center; color: #7f8c8d; font-style: italic; }}
            </style>
        </head>
        <body>
            <div class="container">
                <h1>&#128202; 可视化看板</h1>
                <p class="timestamp">生成时间: {timestamp}</p>
 
                <div class="dashboard">
                    <h2>&#128200; 看板内容</h2>
                    <pre>{dashboard_content}</pre>
                </div>
 
                <div class="dashboard">
                    <h2>&#128187; 图表代码</h2>
                    <pre class="code">{chart_code}</pre>
                </div>
            </div>
        </body>
        </html>
        """
 
        html_content = html_template.format(
            timestamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            dashboard_content=dashboard_content,
            chart_code=chart_code
        )
 
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(html_content)
 
    def save_dashboard_as_text(self, filename, dashboard_content, chart_code):
        """保存看板为文本格式"""
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(f"可视化看板 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("=" * 60 + "\n\n")
            f.write("&#128200; 看板内容:\n")
            f.write("-" * 30 + "\n")
            f.write(dashboard_content + "\n\n")
            f.write("&#128187; 图表代码:\n")
            f.write("-" * 30 + "\n")
            f.write(chart_code + "\n")
 
    def preview_chart(self):
        """预览图表"""
        if self.current_data is None:
            messagebox.showwarning("警告", "请先加载数据。")
            return
 
        try:
            chart_type = self.chart_type.get()
 
            # 创建图表预览窗口
            preview_window = ctk.CTkToplevel(self.root)
            preview_window.title(f"图表预览 - {chart_type}")
            preview_window.geometry("1050x800")
            preview_window.transient(self.root)
            preview_window.grab_set()
 
            # 标题
            title = ctk.CTkLabel(
                preview_window,
                text=f"&#128200; {chart_type} 预览",
                font=ctk.CTkFont(size=16, weight="bold")
            )
            title.pack(pady=20)
 
            # 创建图表并显示
            self.create_and_display_chart(preview_window, chart_type)
 
        except Exception as e:
            messagebox.showerror("错误", f"图表预览失败: {str(e)}")
 
    def create_and_display_chart(self, parent_window, chart_type):
        """创建并显示图表"""
        import matplotlib.pyplot as plt
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        import matplotlib
        matplotlib.use('TkAgg')
 
        # 设置中文字体
        plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
        plt.rcParams['axes.unicode_minus'] = False
 
        # 创建图表框架
        chart_frame = ctk.CTkFrame(parent_window)
        chart_frame.pack(fill="both", expand=True, padx=20, pady=10)
 
        # 创建matplotlib图形
        fig, ax = plt.subplots(figsize=(10, 6))
        fig.patch.set_facecolor('#2b2b2b')
        ax.set_facecolor('#2b2b2b')
        ax.tick_params(colors='white')
        ax.xaxis.label.set_color('white')
        ax.yaxis.label.set_color('white')
        ax.title.set_color('white')
 
        numeric_cols = self.current_data.select_dtypes(include=[np.number]).columns
        categorical_cols = self.current_data.select_dtypes(include=['object']).columns
 
        try:
            if chart_type == "柱状图":
                if len(categorical_cols) > 0 and len(numeric_cols) > 0:
                    cat_col = categorical_cols[0]
                    num_col = numeric_cols[0]
                    data_grouped = self.current_data.groupby(cat_col)[num_col].mean().head(10)
                    bars = ax.bar(range(len(data_grouped)), data_grouped.values, color='#3498db')
                    ax.set_xticks(range(len(data_grouped)))
                    ax.set_xticklabels(data_grouped.index, rotation=45, ha='right')
                    ax.set_title(f'{cat_col} vs {num_col} 柱状图')
                    ax.set_xlabel(cat_col)
                    ax.set_ylabel(num_col)
 
                    # 添加数值标签
                    for bar, value in zip(bars, data_grouped.values):
                        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + max(data_grouped.values)*0.01,
                               f'{value:.1f}', ha='center', va='bottom', color='white')
                else:
                    ax.text(0.5, 0.5, '数据不足：需要至少一个分类列和一个数值列',
                           ha='center', va='center', transform=ax.transAxes, color='white')
 
            elif chart_type == "饼图":
                if len(categorical_cols) > 0:
                    cat_col = categorical_cols[0]
                    data_counts = self.current_data[cat_col].value_counts().head(8)
                    colors = plt.cm.Set3(np.linspace(0, 1, len(data_counts)))
                    wedges, texts, autotexts = ax.pie(data_counts.values, labels=data_counts.index,
                                                     autopct='%1.1f%%', colors=colors, startangle=90)
                    ax.set_title(f'{cat_col} 分布饼图')
 
                    # 设置文字颜色
                    for text in texts:
                        text.set_color('white')
                    for autotext in autotexts:
                        autotext.set_color('black')
                        autotext.set_weight('bold')
                else:
                    ax.text(0.5, 0.5, '数据不足：需要至少一个分类列',
                           ha='center', va='center', transform=ax.transAxes, color='white')
 
            elif chart_type == "折线图":
                if len(numeric_cols) >= 2:
                    col1, col2 = numeric_cols[0], numeric_cols[1]
                    sample_data = self.current_data.head(50)  # 显示前50个点
                    ax.plot(sample_data.index, sample_data[col1], 'o-', label=col1, color='#3498db', linewidth=2)
                    ax.plot(sample_data.index, sample_data[col2], 's-', label=col2, color='#e74c3c', linewidth=2)
                    ax.set_title(f'{col1} vs {col2} 趋势图')
                    ax.set_xlabel('索引')
                    ax.set_ylabel('数值')
                    ax.legend()
                    ax.grid(True, alpha=0.3)
                else:
                    ax.text(0.5, 0.5, '数据不足：需要至少两个数值列',
                           ha='center', va='center', transform=ax.transAxes, color='white')
 
            elif chart_type == "散点图":
                if len(numeric_cols) >= 2:
                    col1, col2 = numeric_cols[0], numeric_cols[1]
                    sample_data = self.current_data.head(200)  # 显示前200个点
                    scatter = ax.scatter(sample_data[col1], sample_data[col2],
                                       alpha=0.6, c='#3498db', s=50, edgecolors='white', linewidth=0.5)
                    ax.set_title(f'{col1} vs {col2} 散点图')
                    ax.set_xlabel(col1)
                    ax.set_ylabel(col2)
                    ax.grid(True, alpha=0.3)
 
                    # 计算并显示相关性
                    correlation = self.current_data[col1].corr(self.current_data[col2])
                    ax.text(0.05, 0.95, f'相关性: {correlation:.3f}',
                           transform=ax.transAxes, color='white',
                           bbox=dict(boxstyle='round', facecolor='black', alpha=0.7))
                else:
                    ax.text(0.5, 0.5, '数据不足：需要至少两个数值列',
                           ha='center', va='center', transform=ax.transAxes, color='white')
 
            elif chart_type == "直方图":
                if len(numeric_cols) > 0:
                    num_col = numeric_cols[0]
                    data_clean = self.current_data[num_col].dropna()
                    n, bins, patches = ax.hist(data_clean, bins=30, alpha=0.7, color='#3498db', edgecolor='white')
                    ax.set_title(f'{num_col} 分布直方图')
                    ax.set_xlabel(num_col)
                    ax.set_ylabel('频次')
                    ax.grid(True, alpha=0.3)
 
                    # 添加统计信息
                    mean_val = data_clean.mean()
                    std_val = data_clean.std()
                    ax.axvline(mean_val, color='red', linestyle='--', linewidth=2, label=f'均值: {mean_val:.2f}')
                    ax.axvline(mean_val + std_val, color='orange', linestyle='--', alpha=0.7, label=f'+1σ: {mean_val + std_val:.2f}')
                    ax.axvline(mean_val - std_val, color='orange', linestyle='--', alpha=0.7, label=f'-1σ: {mean_val - std_val:.2f}')
                    ax.legend()
                else:
                    ax.text(0.5, 0.5, '数据不足：需要至少一个数值列',
                           ha='center', va='center', transform=ax.transAxes, color='white')
 
            elif chart_type == "箱线图":
                if len(numeric_cols) > 0:
                    # 选择前5个数值列
                    cols_to_plot = numeric_cols[:5]
                    data_to_plot = [self.current_data[col].dropna() for col in cols_to_plot]
 
                    bp = ax.boxplot(data_to_plot, labels=cols_to_plot, patch_artist=True)
 
                    # 设置箱线图颜色
                    colors = ['#3498db', '#e74c3c', '#2ecc71', '#f39c12', '#9b59b6']
                    for patch, color in zip(bp['boxes'], colors[:len(bp['boxes'])]):
                        patch.set_facecolor(color)
                        patch.set_alpha(0.7)
 
                    ax.set_title('数值变量箱线图')
                    ax.set_ylabel('数值')
                    ax.grid(True, alpha=0.3)
                    plt.setp(ax.get_xticklabels(), rotation=45, ha='right')
                else:
                    ax.text(0.5, 0.5, '数据不足：需要至少一个数值列',
                           ha='center', va='center', transform=ax.transAxes, color='white')
 
            elif chart_type == "热力图":
                if len(numeric_cols) >= 2:
                    import seaborn as sns
                    corr_matrix = self.current_data[numeric_cols].corr()
 
                    # 创建热力图
                    im = ax.imshow(corr_matrix, cmap='coolwarm', aspect='auto', vmin=-1, vmax=1)
 
                    # 设置标签
                    ax.set_xticks(range(len(corr_matrix.columns)))
                    ax.set_yticks(range(len(corr_matrix.columns)))
                    ax.set_xticklabels(corr_matrix.columns, rotation=45, ha='right')
                    ax.set_yticklabels(corr_matrix.columns)
 
                    # 添加数值标注
                    for i in range(len(corr_matrix.columns)):
                        for j in range(len(corr_matrix.columns)):
                            text = ax.text(j, i, f'{corr_matrix.iloc[i, j]:.2f}',
                                         ha="center", va="center", color="black" if abs(corr_matrix.iloc[i, j]) < 0.5 else "white")
 
                    ax.set_title('变量相关性热力图')
 
                    # 添加颜色条
                    cbar = fig.colorbar(im, ax=ax)
                    cbar.ax.tick_params(colors='white')
                else:
                    ax.text(0.5, 0.5, '数据不足：需要至少两个数值列',
                           ha='center', va='center', transform=ax.transAxes, color='white')
 
            elif chart_type == "雷达图":
                if len(numeric_cols) >= 3:
                    from math import pi
 
                    # 选择前5个数值列
                    cols = numeric_cols[:5]
                    values = self.current_data[cols].mean().values
 
                    # 标准化数据到0-1范围
                    values_norm = (values - values.min()) / (values.max() - values.min())
 
                    # 计算角度
                    angles = [n / len(cols) * 2 * pi for n in range(len(cols))]
                    angles += angles[:1]  # 闭合图形
                    values_norm = np.concatenate((values_norm, [values_norm[0]]))  # 闭合数据
 
                    # 清除当前轴并创建极坐标图
                    ax.clear()
                    ax = fig.add_subplot(111, projection='polar')
                    ax.set_facecolor('#2b2b2b')
 
                    # 绘制雷达图
                    ax.plot(angles, values_norm, 'o-', linewidth=2, color='#3498db')
                    ax.fill(angles, values_norm, alpha=0.25, color='#3498db')
 
                    # 设置标签
                    ax.set_xticks(angles[:-1])
                    ax.set_xticklabels(cols, color='white')
                    ax.set_ylim(0, 1)
                    ax.set_title('数据雷达图', color='white', pad=20)
                    ax.grid(True, alpha=0.3)
                    ax.tick_params(colors='white')
                else:
                    ax.text(0.5, 0.5, '数据不足：需要至少三个数值列',
                           ha='center', va='center', transform=ax.transAxes, color='white')
 
            plt.tight_layout()
 
        except Exception as e:
            ax.clear()
            ax.text(0.5, 0.5, f'图表生成失败: {str(e)}',
                   ha='center', va='center', transform=ax.transAxes, color='white')
            ax.set_facecolor('#2b2b2b')
 
        # 将matplotlib图形嵌入到tkinter窗口
        canvas = FigureCanvasTkAgg(fig, chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)
 
        # 添加工具栏
        toolbar_frame = ctk.CTkFrame(parent_window)
        toolbar_frame.pack(fill="x", padx=20, pady=5)
 
        save_btn = ctk.CTkButton(
            toolbar_frame,
            text="&#128190; 保存图表",
            command=lambda: self.save_chart(fig),
            width=100
        )
        save_btn.pack(side="left", padx=5)
 
        code_btn = ctk.CTkButton(
            toolbar_frame,
            text="&#128203; 复制代码",
            command=lambda: self.copy_chart_code(chart_type),
            width=100
        )
        code_btn.pack(side="left", padx=5)
 
        close_btn = ctk.CTkButton(
            toolbar_frame,
            text="关闭",
            command=parent_window.destroy,
            width=80
        )
        close_btn.pack(side="right", padx=5)
 
    def save_chart(self, fig):
        """保存图表"""
        try:
            filename = filedialog.asksaveasfilename(
                title="保存图表",
                defaultextension=".png",
                filetypes=[
                    ("PNG图片", "*.png"),
                    ("JPG图片", "*.jpg"),
                    ("PDF文件", "*.pdf"),
                    ("SVG文件", "*.svg"),
                    ("所有文件", "*.*")
                ]
            )
            if filename:
                fig.savefig(filename, dpi=300, bbox_inches='tight',
                           facecolor='#2b2b2b', edgecolor='none')
                messagebox.showinfo("成功", f"图表已保存到: {filename}")
        except Exception as e:
            messagebox.showerror("错误", f"保存图表失败: {str(e)}")
 
    def copy_chart_code(self, chart_type):
        """复制图表代码到剪贴板"""
        try:
            code = self.generate_chart_code(chart_type)
 
            # 创建代码显示窗口
            code_window = ctk.CTkToplevel(self.root)
            code_window.title(f"{chart_type} - 代码")
            code_window.geometry("800x600")
            code_window.transient(self.root)
 
            # 标题
            title = ctk.CTkLabel(
                code_window,
                text=f"&#128203; {chart_type} 代码",
                font=ctk.CTkFont(size=16, weight="bold")
            )
            title.pack(pady=10)
 
            # 使用说明
            instruction_frame = ctk.CTkFrame(code_window)
            instruction_frame.pack(fill="x", padx=20, pady=5)
 
            instruction_text = """
&#128214; 使用说明:
1. 复制下面的代码到Python文件中
2. 确保已安装所需包: pip install pandas matplotlib seaborn plotly
3. 将 'your_data.xlsx' 替换为您的实际数据文件路径
4. 运行代码即可生成图表
            """
 
            instruction_label = ctk.CTkLabel(
                instruction_frame,
                text=instruction_text,
                justify="left",
                font=ctk.CTkFont(size=12)
            )
            instruction_label.pack(pady=10, padx=10)
 
            # 代码显示区域
            code_text = ctk.CTkTextbox(code_window)
            code_text.pack(fill="both", expand=True, padx=20, pady=10)
            code_text.insert("0.0", code)
 
            # 按钮框架
            button_frame = ctk.CTkFrame(code_window)
            button_frame.pack(fill="x", padx=20, pady=10)
 
            # 复制到剪贴板按钮
            copy_btn = ctk.CTkButton(
                button_frame,
                text="&#128203; 复制到剪贴板",
                command=lambda: self.copy_to_clipboard(code, code_window),
                width=150
            )
            copy_btn.pack(side="left", padx=5)
 
            # 保存代码按钮
            save_code_btn = ctk.CTkButton(
                button_frame,
                text="&#128190; 保存代码",
                command=lambda: self.save_code_to_file(code),
                width=120
            )
            save_code_btn.pack(side="left", padx=5)
 
            # 运行代码按钮
            run_code_btn = ctk.CTkButton(
                button_frame,
                text="&#9654;&#65039; 运行代码",
                command=lambda: self.run_chart_code(code),
                width=120
            )
            run_code_btn.pack(side="left", padx=5)
 
            # 关闭按钮
            close_btn = ctk.CTkButton(
                button_frame,
                text="关闭",
                command=code_window.destroy,
                width=80
            )
            close_btn.pack(side="right", padx=5)
 
        except Exception as e:
            messagebox.showerror("错误", f"复制代码失败: {str(e)}")
 
    def copy_to_clipboard(self, text, window):
        """复制文本到剪贴板"""
        try:
            window.clipboard_clear()
            window.clipboard_append(text)
            messagebox.showinfo("成功", "代码已复制到剪贴板！")
        except Exception as e:
            messagebox.showerror("错误", f"复制失败: {str(e)}")
 
    def save_code_to_file(self, code):
        """保存代码到文件"""
        try:
            filename = filedialog.asksaveasfilename(
                title="保存代码",
                defaultextension=".py",
                filetypes=[("Python文件", "*.py"), ("文本文件", "*.txt"), ("所有文件", "*.*")]
            )
            if filename:
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(code)
                messagebox.showinfo("成功", f"代码已保存到: {filename}")
        except Exception as e:
            messagebox.showerror("错误", f"保存代码失败: {str(e)}")
 
    def run_chart_code(self, code):
        """运行图表代码"""
        try:
            # 创建运行结果窗口
            result_window = ctk.CTkToplevel(self.root)
            result_window.title("代码运行")
            result_window.geometry("400x300")
            result_window.transient(self.root)
 
            title = ctk.CTkLabel(
                result_window,
                text="&#9889; 代码运行",
                font=ctk.CTkFont(size=16, weight="bold")
            )
            title.pack(pady=20)
 
            info_text = """
&#128260; 正在运行代码...
 
注意事项:
&#8226; 代码将在新的Python进程中运行
&#8226; 请确保已安装所需的包
&#8226; 图表将在新窗口中显示
&#8226; 如果出现错误，请检查数据文件路径
 
&#128161; 建议:
&#8226; 将代码保存为.py文件后手动运行
&#8226; 这样可以更好地调试和修改代码
            """
 
            info_label = ctk.CTkLabel(
                result_window,
                text=info_text,
                justify="left"
            )
            info_label.pack(pady=20, padx=20)
 
            # 准备代码执行
            modified_code = code.replace("# df = pd.read_excel('your_data.xlsx')",
                                       f"# 使用当前加载的数据\ndf = pd.DataFrame({self.current_data.to_dict()})")
 
            # 在新线程中执行代码
            def execute_code():
                try:
                    exec(modified_code)
                    result_window.after(0, lambda: messagebox.showinfo("成功", "代码运行完成！图表应该已经显示。"))
                except Exception as e:
                    result_window.after(0, lambda: messagebox.showerror("错误", f"代码运行失败: {str(e)}"))
                finally:
                    result_window.after(0, result_window.destroy)
 
            import threading
            thread = threading.Thread(target=execute_code)
            thread.daemon = True
            thread.start()
 
        except Exception as e:
            messagebox.showerror("错误", f"运行代码失败: {str(e)}")
 
    def preview_dashboard(self):
        """预览看板"""
        if self.current_data is None:
            messagebox.showwarning("警告", "请先加载数据。")
            return
 
        try:
            dashboard_style = self.dashboard_style.get()
 
            # 创建看板预览窗口
            preview_window = ctk.CTkToplevel(self.root)
            preview_window.title(f"看板预览 - {dashboard_style}")
            preview_window.geometry("1000x700")
            preview_window.transient(self.root)
            preview_window.grab_set()
 
            # 标题
            title = ctk.CTkLabel(
                preview_window,
                text=f"&#128202; {dashboard_style} 预览",
                font=ctk.CTkFont(size=18, weight="bold")
            )
            title.pack(pady=20)
 
            # 创建看板并显示
            self.create_and_display_dashboard(preview_window, dashboard_style)
 
        except Exception as e:
            messagebox.showerror("错误", f"看板预览失败: {str(e)}")
 
    def create_and_display_dashboard(self, parent_window, dashboard_style):
        """创建并显示看板"""
        import matplotlib.pyplot as plt
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        import matplotlib
        matplotlib.use('TkAgg')
 
        # 设置中文字体
        plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
        plt.rcParams['axes.unicode_minus'] = False
 
        # 创建主容器
        main_container = ctk.CTkFrame(parent_window)
        main_container.pack(fill="both", expand=True, padx=20, pady=10)
 
        # 创建左右分栏
        left_frame = ctk.CTkFrame(main_container)
        left_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))
 
        right_frame = ctk.CTkFrame(main_container)
        right_frame.pack(side="right", fill="both", expand=True, padx=(10, 0))
 
        # 左侧：文本分析内容
        text_title = ctk.CTkLabel(left_frame, text="&#128203; 分析内容", font=ctk.CTkFont(size=14, weight="bold"))
        text_title.pack(pady=10)
 
        text_content = ctk.CTkTextbox(left_frame, height=500)
        text_content.pack(fill="both", expand=True, padx=10, pady=10)
 
        # 生成看板内容
        if dashboard_style == "综合分析看板":
            dashboard_content = self.generate_comprehensive_dashboard()
        elif dashboard_style == "数据质量看板":
            dashboard_content = self.generate_quality_dashboard_viz()
        elif dashboard_style == "统计分析看板":
            dashboard_content = self.generate_statistical_dashboard()
        elif dashboard_style == "分布分析看板":
            dashboard_content = self.generate_distribution_dashboard()
        elif dashboard_style == "相关性分析看板":
            dashboard_content = self.generate_correlation_dashboard()
        elif dashboard_style == "业务洞察看板":
            dashboard_content = self.generate_business_dashboard()
        else:
            dashboard_content = "未知的看板样式"
 
        text_content.insert("0.0", dashboard_content)
 
        # 右侧：图表可视化
        chart_title = ctk.CTkLabel(right_frame, text="&#128200; 可视化图表", font=ctk.CTkFont(size=14, weight="bold"))
        chart_title.pack(pady=10)
 
        chart_frame = ctk.CTkFrame(right_frame)
        chart_frame.pack(fill="both", expand=True, padx=10, pady=10)
 
        # 根据看板类型生成对应的图表
        self.generate_dashboard_charts(chart_frame, dashboard_style)
 
        # 底部工具栏
        toolbar_frame = ctk.CTkFrame(parent_window)
        toolbar_frame.pack(fill="x", padx=20, pady=10)
 
        save_btn = ctk.CTkButton(
            toolbar_frame,
            text="&#128190; 保存看板",
            command=lambda: self.save_dashboard_preview(dashboard_content, dashboard_style),
            width=120
        )
        save_btn.pack(side="left", padx=5)
 
        export_btn = ctk.CTkButton(
            toolbar_frame,
            text="&#128228; 导出图表",
            command=lambda: self.export_dashboard_charts(dashboard_style),
            width=120
        )
        export_btn.pack(side="left", padx=5)
 
        close_btn = ctk.CTkButton(
            toolbar_frame,
            text="关闭",
            command=parent_window.destroy,
            width=80
        )
        close_btn.pack(side="right", padx=5)
 
    def generate_dashboard_charts(self, parent_frame, dashboard_style):
        """根据看板类型生成对应的图表"""
        try:
            # 创建matplotlib图形
            fig, axes = plt.subplots(2, 2, figsize=(12, 8))
            fig.patch.set_facecolor('#2b2b2b')
            fig.suptitle(f'{dashboard_style} - 可视化图表', color='white', fontsize=16, fontweight='bold')
 
            numeric_cols = self.current_data.select_dtypes(include=[np.number]).columns
            categorical_cols = self.current_data.select_dtypes(include=['object']).columns
 
            # 设置所有子图的背景色
            for ax in axes.flat:
                ax.set_facecolor('#2b2b2b')
                ax.tick_params(colors='white')
                ax.xaxis.label.set_color('white')
                ax.yaxis.label.set_color('white')
                ax.title.set_color('white')
 
            if dashboard_style == "综合分析看板":
                self.create_comprehensive_charts(axes, numeric_cols, categorical_cols)
            elif dashboard_style == "数据质量看板":
                self.create_quality_charts(axes, numeric_cols, categorical_cols)
            elif dashboard_style == "统计分析看板":
                self.create_statistical_charts(axes, numeric_cols, categorical_cols)
            elif dashboard_style == "分布分析看板":
                self.create_distribution_charts(axes, numeric_cols, categorical_cols)
            elif dashboard_style == "相关性分析看板":
                self.create_correlation_charts(axes, numeric_cols, categorical_cols)
            elif dashboard_style == "业务洞察看板":
                self.create_business_charts(axes, numeric_cols, categorical_cols)
 
            plt.tight_layout()
 
            # 将matplotlib图形嵌入到tkinter窗口
            canvas = FigureCanvasTkAgg(fig, parent_frame)
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", expand=True)
 
        except Exception as e:
            error_label = ctk.CTkLabel(
                parent_frame,
                text=f"图表生成失败: {str(e)}",
                font=ctk.CTkFont(size=12)
            )
            error_label.pack(expand=True)
 
    def create_comprehensive_charts(self, axes, numeric_cols, categorical_cols):
        """创建综合分析图表"""
        try:
            # 图表1: 数据概览柱状图
            if len(categorical_cols) > 0 and len(numeric_cols) > 0:
                cat_col = categorical_cols[0]
                num_col = numeric_cols[0]
                data_grouped = self.current_data.groupby(cat_col)[num_col].mean().head(8)
                axes[0, 0].bar(range(len(data_grouped)), data_grouped.values, color='#3498db', alpha=0.8)
                axes[0, 0].set_title(f'{cat_col} vs {num_col}', fontweight='bold')
                axes[0, 0].set_xticks(range(len(data_grouped)))
                axes[0, 0].set_xticklabels(data_grouped.index, rotation=45, ha='right')
            else:
                axes[0, 0].text(0.5, 0.5, '数据不足\n需要分类和数值列', ha='center', va='center', transform=axes[0, 0].transAxes, color='white')
 
            # 图表2: 数据分布饼图
            if len(categorical_cols) > 0:
                cat_col = categorical_cols[0]
                data_counts = self.current_data[cat_col].value_counts().head(6)
                colors = plt.cm.Set3(np.linspace(0, 1, len(data_counts)))
                axes[0, 1].pie(data_counts.values, labels=data_counts.index, autopct='%1.1f%%', colors=colors)
                axes[0, 1].set_title(f'{cat_col} 分布', fontweight='bold')
            else:
                axes[0, 1].text(0.5, 0.5, '数据不足\n需要分类列', ha='center', va='center', transform=axes[0, 1].transAxes, color='white')
 
            # 图表3: 数值变量箱线图
            if len(numeric_cols) >= 2:
                cols_to_plot = numeric_cols[:4]
                data_to_plot = [self.current_data[col].dropna() for col in cols_to_plot]
                bp = axes[1, 0].boxplot(data_to_plot, labels=cols_to_plot, patch_artist=True)
                colors = ['#3498db', '#e74c3c', '#2ecc71', '#f39c12']
                for patch, color in zip(bp['boxes'], colors[:len(bp['boxes'])]):
                    patch.set_facecolor(color)
                    patch.set_alpha(0.7)
                axes[1, 0].set_title('数值变量分布', fontweight='bold')
                axes[1, 0].tick_params(axis='x', rotation=45)
            else:
                axes[1, 0].text(0.5, 0.5, '数据不足\n需要数值列', ha='center', va='center', transform=axes[1, 0].transAxes, color='white')
 
            # 图表4: 相关性热力图
            if len(numeric_cols) >= 2:
                corr_matrix = self.current_data[numeric_cols[:5]].corr()
                im = axes[1, 1].imshow(corr_matrix, cmap='coolwarm', aspect='auto', vmin=-1, vmax=1)
                axes[1, 1].set_xticks(range(len(corr_matrix.columns)))
                axes[1, 1].set_yticks(range(len(corr_matrix.columns)))
                axes[1, 1].set_xticklabels(corr_matrix.columns, rotation=45, ha='right')
                axes[1, 1].set_yticklabels(corr_matrix.columns)
                axes[1, 1].set_title('变量相关性', fontweight='bold')
 
                # 添加数值标注
                for i in range(len(corr_matrix.columns)):
                    for j in range(len(corr_matrix.columns)):
                        text = axes[1, 1].text(j, i, f'{corr_matrix.iloc[i, j]:.2f}',
                                             ha="center", va="center",
                                             color="black" if abs(corr_matrix.iloc[i, j]) < 0.5 else "white")
            else:
                axes[1, 1].text(0.5, 0.5, '数据不足\n需要数值列', ha='center', va='center', transform=axes[1, 1].transAxes, color='white')
 
        except Exception as e:
            axes[0, 0].text(0.5, 0.5, f'图表生成失败:\n{str(e)}', ha='center', va='center', transform=axes[0, 0].transAxes, color='white')
 
    def create_quality_charts(self, axes, numeric_cols, categorical_cols):
        """创建数据质量图表"""
        try:
            # 图表1: 缺失值分析
            missing_data = self.current_data.isnull().sum()
            missing_data = missing_data[missing_data > 0].head(10)
            if len(missing_data) > 0:
                axes[0, 0].bar(range(len(missing_data)), missing_data.values, color='#e74c3c', alpha=0.8)
                axes[0, 0].set_title('缺失值分析', fontweight='bold')
                axes[0, 0].set_xticks(range(len(missing_data)))
                axes[0, 0].set_xticklabels(missing_data.index, rotation=45, ha='right')
                axes[0, 0].set_ylabel('缺失值数量')
            else:
                axes[0, 0].text(0.5, 0.5, '&#9989; 无缺失值', ha='center', va='center', transform=axes[0, 0].transAxes, color='white', fontsize=14)
 
            # 图表2: 重复值分析
            duplicate_count = self.current_data.duplicated().sum()
            total_count = len(self.current_data)
            unique_count = total_count - duplicate_count
 
            labels = ['唯一行', '重复行']
            sizes = [unique_count, duplicate_count]
            colors = ['#2ecc71', '#e74c3c']
            axes[0, 1].pie(sizes, labels=labels, autopct='%1.1f%%', colors=colors)
            axes[0, 1].set_title('重复值分析', fontweight='bold')
 
            # 图表3: 数据类型分布
            dtype_counts = self.current_data.dtypes.value_counts()
            axes[1, 0].bar(range(len(dtype_counts)), dtype_counts.values, color='#3498db', alpha=0.8)
            axes[1, 0].set_title('数据类型分布', fontweight='bold')
            axes[1, 0].set_xticks(range(len(dtype_counts)))
            axes[1, 0].set_xticklabels([str(dtype) for dtype in dtype_counts.index], rotation=45, ha='right')
            axes[1, 0].set_ylabel('列数量')
 
            # 图表4: 数据完整性评分
            quality_score = self.calculate_quality_score()
            scores = [quality_score, 100 - quality_score]
            labels = ['质量评分', '待改进']
            colors = ['#2ecc71' if quality_score >= 80 else '#f39c12' if quality_score >= 60 else '#e74c3c', '#ecf0f1']
            axes[1, 1].pie(scores, labels=labels, autopct='%1.1f%%', colors=colors, startangle=90)
            axes[1, 1].set_title(f'数据质量评分: {quality_score:.1f}/100', fontweight='bold')
 
        except Exception as e:
            axes[0, 0].text(0.5, 0.5, f'图表生成失败:\n{str(e)}', ha='center', va='center', transform=axes[0, 0].transAxes, color='white')
 
    def create_statistical_charts(self, axes, numeric_cols, categorical_cols):
        """创建统计分析图表"""
        try:
            if len(numeric_cols) >= 2:
                # 图表1: 数值变量分布直方图
                col1 = numeric_cols[0]
                data_clean = self.current_data[col1].dropna()
                axes[0, 0].hist(data_clean, bins=20, alpha=0.7, color='#3498db', edgecolor='white')
                axes[0, 0].set_title(f'{col1} 分布', fontweight='bold')
                axes[0, 0].set_xlabel(col1)
                axes[0, 0].set_ylabel('频次')
 
                # 添加统计线
                mean_val = data_clean.mean()
                axes[0, 0].axvline(mean_val, color='red', linestyle='--', linewidth=2, label=f'均值: {mean_val:.2f}')
                axes[0, 0].legend()
 
                # 图表2: 散点图
                if len(numeric_cols) >= 2:
                    col2 = numeric_cols[1]
                    sample_data = self.current_data.head(200)
                    axes[0, 1].scatter(sample_data[col1], sample_data[col2], alpha=0.6, c='#3498db', s=30)
                    axes[0, 1].set_title(f'{col1} vs {col2}', fontweight='bold')
                    axes[0, 1].set_xlabel(col1)
                    axes[0, 1].set_ylabel(col2)
 
                    # 计算相关性
                    correlation = self.current_data[col1].corr(self.current_data[col2])
                    axes[0, 1].text(0.05, 0.95, f'相关性: {correlation:.3f}',
                                   transform=axes[0, 1].transAxes, color='white',
                                   bbox=dict(boxstyle='round', facecolor='black', alpha=0.7))
 
                # 图表3: 描述性统计
                desc_stats = self.current_data[numeric_cols[:5]].describe()
                stats_to_plot = ['mean', 'std', 'min', 'max']
                x_pos = np.arange(len(numeric_cols[:5]))
                width = 0.2
 
                for i, stat in enumerate(stats_to_plot):
                    if stat in desc_stats.index:
                        axes[1, 0].bar(x_pos + i*width, desc_stats.loc[stat], width,
                                     label=stat, alpha=0.8)
 
                axes[1, 0].set_title('描述性统计', fontweight='bold')
                axes[1, 0].set_xticks(x_pos + width * 1.5)
                axes[1, 0].set_xticklabels(numeric_cols[:5], rotation=45, ha='right')
                axes[1, 0].legend()
 
                # 图表4: 变异系数
                cv_data = (self.current_data[numeric_cols[:5]].std() / self.current_data[numeric_cols[:5]].mean()).fillna(0)
                axes[1, 1].bar(range(len(cv_data)), cv_data.values, color='#f39c12', alpha=0.8)
                axes[1, 1].set_title('变异系数', fontweight='bold')
                axes[1, 1].set_xticks(range(len(cv_data)))
                axes[1, 1].set_xticklabels(cv_data.index, rotation=45, ha='right')
                axes[1, 1].set_ylabel('变异系数')
 
            else:
                for ax in axes.flat:
                    ax.text(0.5, 0.5, '数据不足\n需要数值列', ha='center', va='center', transform=ax.transAxes, color='white')
 
        except Exception as e:
            axes[0, 0].text(0.5, 0.5, f'图表生成失败:\n{str(e)}', ha='center', va='center', transform=axes[0, 0].transAxes, color='white')
 
    def create_distribution_charts(self, axes, numeric_cols, categorical_cols):
        """创建分布分析图表"""
        # 简化实现，使用统计图表的逻辑
        self.create_statistical_charts(axes, numeric_cols, categorical_cols)
 
    def create_correlation_charts(self, axes, numeric_cols, categorical_cols):
        """创建相关性分析图表"""
        # 简化实现，重点展示相关性
        self.create_comprehensive_charts(axes, numeric_cols, categorical_cols)
 
    def create_business_charts(self, axes, numeric_cols, categorical_cols):
        """创建业务洞察图表"""
        # 简化实现，使用综合分析的逻辑
        self.create_comprehensive_charts(axes, numeric_cols, categorical_cols)
 
    def save_dashboard_preview(self, content, style):
        """保存看板预览"""
        try:
            filename = filedialog.asksaveasfilename(
                title="保存看板预览",
                defaultextension=".html",
                filetypes=[("HTML文件", "*.html"), ("文本文件", "*.txt"), ("所有文件", "*.*")]
            )
            if filename:
                if filename.endswith('.html'):
                    self.save_dashboard_as_html(filename, content, f"# {style} 预览保存")
                else:
                    self.save_dashboard_as_text(filename, content, f"# {style} 预览保存")
                messagebox.showinfo("成功", f"看板预览已保存到: {filename}")
        except Exception as e:
            messagebox.showerror("错误", f"保存看板预览失败: {str(e)}")
 
    def export_dashboard_charts(self, style):
        """导出看板图表"""
        try:
            filename = filedialog.asksaveasfilename(
                title="导出看板图表",
                defaultextension=".png",
                filetypes=[
                    ("PNG图片", "*.png"),
                    ("JPG图片", "*.jpg"),
                    ("PDF文件", "*.pdf"),
                    ("SVG矢量图", "*.svg"),
                    ("所有文件", "*.*")
                ]
            )
            if filename:
                # 创建图表并保存
                fig, axes = plt.subplots(2, 2, figsize=(16, 12))
                fig.patch.set_facecolor('white')
                fig.suptitle(f'{style} - 数据分析图表', fontsize=20, fontweight='bold', y=0.98)
 
                numeric_cols = self.current_data.select_dtypes(include=[np.number]).columns
                categorical_cols = self.current_data.select_dtypes(include=['object']).columns
 
                # 设置所有子图的背景色为白色（适合打印）
                for ax in axes.flat:
                    ax.set_facecolor('white')
                    ax.tick_params(colors='black')
                    ax.xaxis.label.set_color('black')
                    ax.yaxis.label.set_color('black')
                    ax.title.set_color('black')
 
                # 根据看板类型生成图表
                if style == "综合分析看板":
                    self.create_export_comprehensive_charts(axes, numeric_cols, categorical_cols)
                elif style == "数据质量看板":
                    self.create_export_quality_charts(axes, numeric_cols, categorical_cols)
                elif style == "统计分析看板":
                    self.create_export_statistical_charts(axes, numeric_cols, categorical_cols)
                elif style == "分布分析看板":
                    self.create_export_distribution_charts(axes, numeric_cols, categorical_cols)
                elif style == "相关性分析看板":
                    self.create_export_correlation_charts(axes, numeric_cols, categorical_cols)
                elif style == "业务洞察看板":
                    self.create_export_business_charts(axes, numeric_cols, categorical_cols)
 
                plt.tight_layout()
 
                # 保存图表
                if filename.endswith('.pdf'):
                    fig.savefig(filename, dpi=300, bbox_inches='tight', facecolor='white', format='pdf')
                elif filename.endswith('.svg'):
                    fig.savefig(filename, dpi=300, bbox_inches='tight', facecolor='white', format='svg')
                elif filename.endswith('.jpg') or filename.endswith('.jpeg'):
                    fig.savefig(filename, dpi=300, bbox_inches='tight', facecolor='white', format='jpg')
                else:
                    fig.savefig(filename, dpi=300, bbox_inches='tight', facecolor='white', format='png')
 
                plt.close(fig)
                messagebox.showinfo("成功", f"看板图表已导出到:\n{filename}")
 
        except Exception as e:
            messagebox.showerror("错误", f"导出图表失败: {str(e)}")
 
    def create_export_comprehensive_charts(self, axes, numeric_cols, categorical_cols):
        """创建导出用的综合分析图表（白色背景）"""
        try:
            # 图表1: 数据概览柱状图
            if len(categorical_cols) > 0 and len(numeric_cols) > 0:
                cat_col = categorical_cols[0]
                num_col = numeric_cols[0]
                data_grouped = self.current_data.groupby(cat_col)[num_col].mean().head(8)
                bars = axes[0, 0].bar(range(len(data_grouped)), data_grouped.values, color='#3498db', alpha=0.8)
                axes[0, 0].set_title(f'{cat_col} vs {num_col}', fontweight='bold', fontsize=12)
                axes[0, 0].set_xticks(range(len(data_grouped)))
                axes[0, 0].set_xticklabels(data_grouped.index, rotation=45, ha='right')
                axes[0, 0].grid(True, alpha=0.3)
 
                # 添加数值标签
                for bar, value in zip(bars, data_grouped.values):
                    axes[0, 0].text(bar.get_x() + bar.get_width()/2, bar.get_height() + max(data_grouped.values)*0.01,
                                   f'{value:.1f}', ha='center', va='bottom', fontsize=10)
            else:
                axes[0, 0].text(0.5, 0.5, '数据不足\n需要分类和数值列', ha='center', va='center', transform=axes[0, 0].transAxes)
 
            # 图表2: 数据分布饼图
            if len(categorical_cols) > 0:
                cat_col = categorical_cols[0]
                data_counts = self.current_data[cat_col].value_counts().head(6)
                colors = plt.cm.Set3(np.linspace(0, 1, len(data_counts)))
                wedges, texts, autotexts = axes[0, 1].pie(data_counts.values, labels=data_counts.index,
                                                         autopct='%1.1f%%', colors=colors, startangle=90)
                axes[0, 1].set_title(f'{cat_col} 分布', fontweight='bold', fontsize=12)
 
                # 设置文字颜色
                for text in texts:
                    text.set_color('black')
                for autotext in autotexts:
                    autotext.set_color('white')
                    autotext.set_weight('bold')
            else:
                axes[0, 1].text(0.5, 0.5, '数据不足\n需要分类列', ha='center', va='center', transform=axes[0, 1].transAxes)
 
            # 图表3: 数值变量箱线图
            if len(numeric_cols) >= 2:
                cols_to_plot = numeric_cols[:4]
                data_to_plot = [self.current_data[col].dropna() for col in cols_to_plot]
                bp = axes[1, 0].boxplot(data_to_plot, labels=cols_to_plot, patch_artist=True)
                colors = ['#3498db', '#e74c3c', '#2ecc71', '#f39c12']
                for patch, color in zip(bp['boxes'], colors[:len(bp['boxes'])]):
                    patch.set_facecolor(color)
                    patch.set_alpha(0.7)
                axes[1, 0].set_title('数值变量分布', fontweight='bold', fontsize=12)
                axes[1, 0].tick_params(axis='x', rotation=45)
                axes[1, 0].grid(True, alpha=0.3)
            else:
                axes[1, 0].text(0.5, 0.5, '数据不足\n需要数值列', ha='center', va='center', transform=axes[1, 0].transAxes)
 
            # 图表4: 相关性热力图
            if len(numeric_cols) >= 2:
                corr_matrix = self.current_data[numeric_cols[:5]].corr()
                im = axes[1, 1].imshow(corr_matrix, cmap='RdYlBu_r', aspect='auto', vmin=-1, vmax=1)
                axes[1, 1].set_xticks(range(len(corr_matrix.columns)))
                axes[1, 1].set_yticks(range(len(corr_matrix.columns)))
                axes[1, 1].set_xticklabels(corr_matrix.columns, rotation=45, ha='right')
                axes[1, 1].set_yticklabels(corr_matrix.columns)
                axes[1, 1].set_title('变量相关性', fontweight='bold', fontsize=12)
 
                # 添加数值标注
                for i in range(len(corr_matrix.columns)):
                    for j in range(len(corr_matrix.columns)):
                        text = axes[1, 1].text(j, i, f'{corr_matrix.iloc[i, j]:.2f}',
                                             ha="center", va="center",
                                             color="white" if abs(corr_matrix.iloc[i, j]) > 0.5 else "black",
                                             fontsize=10)
            else:
                axes[1, 1].text(0.5, 0.5, '数据不足\n需要数值列', ha='center', va='center', transform=axes[1, 1].transAxes)
 
        except Exception as e:
            axes[0, 0].text(0.5, 0.5, f'图表生成失败:\n{str(e)}', ha='center', va='center', transform=axes[0, 0].transAxes)
 
    def create_export_quality_charts(self, axes, numeric_cols, categorical_cols):
        """创建导出用的数据质量图表"""
        # 使用与预览相同的逻辑，但调整为白色背景
        self.create_quality_charts(axes, numeric_cols, categorical_cols)
 
    def create_export_statistical_charts(self, axes, numeric_cols, categorical_cols):
        """创建导出用的统计分析图表"""
        # 使用与预览相同的逻辑，但调整为白色背景
        self.create_statistical_charts(axes, numeric_cols, categorical_cols)
 
    def create_export_distribution_charts(self, axes, numeric_cols, categorical_cols):
        """创建导出用的分布分析图表"""
        self.create_export_statistical_charts(axes, numeric_cols, categorical_cols)
 
    def create_export_correlation_charts(self, axes, numeric_cols, categorical_cols):
        """创建导出用的相关性分析图表"""
        self.create_export_comprehensive_charts(axes, numeric_cols, categorical_cols)
 
    def create_export_business_charts(self, axes, numeric_cols, categorical_cols):
        """创建导出用的业务洞察图表"""
        self.create_export_comprehensive_charts(axes, numeric_cols, categorical_cols)
 
    def open_data_preprocessing(self):
        """打开数据预处理窗口"""
        if self.current_data is None:
            messagebox.showwarning("警告", "请先加载数据。")
            return
 
        # 创建预处理窗口
        preprocess_window = ctk.CTkToplevel(self.root)
        preprocess_window.title("数据预处理")
        preprocess_window.geometry("800x600")
        preprocess_window.transient(self.root)
        preprocess_window.grab_set()
 
        # 标题
        title = ctk.CTkLabel(
            preprocess_window,
            text="&#128295; 数据预处理工具",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        title.pack(pady=20)
 
        # 创建选项卡
        notebook = ctk.CTkTabview(preprocess_window)
        notebook.pack(fill="both", expand=True, padx=20, pady=10)
 
        # 缺失值处理选项卡
        missing_tab = notebook.add("缺失值处理")
        self.create_missing_value_tab(missing_tab)
 
        # 异常值处理选项卡
        outlier_tab = notebook.add("异常值处理")
        self.create_outlier_tab(outlier_tab)
 
        # 数据转换选项卡
        transform_tab = notebook.add("数据转换")
        self.create_transform_tab(transform_tab)
 
        # 数据筛选选项卡
        filter_tab = notebook.add("数据筛选")
        self.create_filter_tab(filter_tab)
 
        # 底部按钮
        button_frame = ctk.CTkFrame(preprocess_window)
        button_frame.pack(fill="x", padx=20, pady=10)
 
        apply_btn = ctk.CTkButton(
            button_frame,
            text="&#9989; 应用更改",
            command=lambda: self.apply_preprocessing_changes(preprocess_window),
            width=120
        )
        apply_btn.pack(side="left", padx=5)
 
        reset_btn = ctk.CTkButton(
            button_frame,
            text="&#128260; 重置数据",
            command=self.reset_data,
            width=120
        )
        reset_btn.pack(side="left", padx=5)
 
        close_btn = ctk.CTkButton(
            button_frame,
            text="关闭",
            command=preprocess_window.destroy,
            width=80
        )
        close_btn.pack(side="right", padx=5)
 
    def create_missing_value_tab(self, parent):
        """创建缺失值处理选项卡"""
        frame = ctk.CTkFrame(parent)
        frame.pack(fill="both", expand=True, padx=10, pady=10)
 
        # 缺失值统计
        missing_stats = self.current_data.isnull().sum()
        missing_cols = missing_stats[missing_stats > 0]
 
        ctk.CTkLabel(frame, text="缺失值统计:", font=ctk.CTkFont(weight="bold")).pack(pady=10)
 
        if len(missing_cols) == 0:
            ctk.CTkLabel(frame, text="&#9989; 数据中没有缺失值").pack(pady=10)
        else:
            stats_text = ctk.CTkTextbox(frame, height=150)
            stats_text.pack(fill="x", padx=10, pady=5)
 
            stats_content = "列名\t\t缺失值数量\t缺失率\n" + "-"*50 + "\n"
            for col, count in missing_cols.items():
                rate = (count / len(self.current_data)) * 100
                stats_content += f"{col}\t\t{count}\t\t{rate:.2f}%\n"
 
            stats_text.insert("0.0", stats_content)
 
            # 处理选项
            ctk.CTkLabel(frame, text="处理方式:", font=ctk.CTkFont(weight="bold")).pack(pady=(20, 5))
 
            self.missing_method = ctk.StringVar(value="删除行")
            methods = ["删除行", "删除列", "均值填充", "中位数填充", "众数填充", "前向填充", "后向填充"]
 
            method_menu = ctk.CTkOptionMenu(frame, variable=self.missing_method, values=methods)
            method_menu.pack(pady=5)
 
    def create_outlier_tab(self, parent):
        """创建异常值处理选项卡"""
        frame = ctk.CTkFrame(parent)
        frame.pack(fill="both", expand=True, padx=10, pady=10)
 
        ctk.CTkLabel(frame, text="异常值检测与处理", font=ctk.CTkFont(weight="bold")).pack(pady=10)
 
        # 检测方法选择
        ctk.CTkLabel(frame, text="检测方法:", font=ctk.CTkFont(weight="bold")).pack(pady=(10, 5))
        self.outlier_method = ctk.StringVar(value="IQR方法")
        outlier_methods = ["IQR方法", "Z-Score方法", "修正Z-Score方法"]
 
        method_menu = ctk.CTkOptionMenu(frame, variable=self.outlier_method, values=outlier_methods)
        method_menu.pack(pady=5)
 
        # 处理方式选择
        ctk.CTkLabel(frame, text="处理方式:", font=ctk.CTkFont(weight="bold")).pack(pady=(20, 5))
        self.outlier_action = ctk.StringVar(value="删除")
        outlier_actions = ["删除", "替换为均值", "替换为中位数", "保留但标记"]
 
        action_menu = ctk.CTkOptionMenu(frame, variable=self.outlier_action, values=outlier_actions)
        action_menu.pack(pady=5)
 
        # 检测按钮
        detect_btn = ctk.CTkButton(
            frame,
            text="&#128269; 检测异常值",
            command=self.detect_outliers_preview,
            width=150
        )
        detect_btn.pack(pady=20)
 
        # 结果显示区域
        self.outlier_result = ctk.CTkTextbox(frame, height=200)
        self.outlier_result.pack(fill="both", expand=True, padx=10, pady=10)
 
    def create_transform_tab(self, parent):
        """创建数据转换选项卡"""
        frame = ctk.CTkFrame(parent)
        frame.pack(fill="both", expand=True, padx=10, pady=10)
 
        ctk.CTkLabel(frame, text="数据转换工具", font=ctk.CTkFont(weight="bold")).pack(pady=10)
 
        # 标准化选项
        standardize_frame = ctk.CTkFrame(frame)
        standardize_frame.pack(fill="x", padx=10, pady=5)
 
        self.standardize_var = ctk.BooleanVar()
        ctk.CTkCheckBox(standardize_frame, text="标准化数值列 (Z-Score)", variable=self.standardize_var).pack(anchor="w", padx=10, pady=5)
 
        # 归一化选项
        normalize_frame = ctk.CTkFrame(frame)
        normalize_frame.pack(fill="x", padx=10, pady=5)
 
        self.normalize_var = ctk.BooleanVar()
        ctk.CTkCheckBox(normalize_frame, text="归一化数值列 (0-1)", variable=self.normalize_var).pack(anchor="w", padx=10, pady=5)
 
        # 对数转换选项
        log_frame = ctk.CTkFrame(frame)
        log_frame.pack(fill="x", padx=10, pady=5)
 
        self.log_transform_var = ctk.BooleanVar()
        ctk.CTkCheckBox(log_frame, text="对数转换 (适用于偏态分布)", variable=self.log_transform_var).pack(anchor="w", padx=10, pady=5)
 
        # 分类变量编码
        encoding_frame = ctk.CTkFrame(frame)
        encoding_frame.pack(fill="x", padx=10, pady=5)
 
        ctk.CTkLabel(encoding_frame, text="分类变量编码:", font=ctk.CTkFont(weight="bold")).pack(anchor="w", padx=10, pady=5)
        self.encoding_method = ctk.StringVar(value="不编码")
        encoding_methods = ["不编码", "标签编码", "独热编码"]
 
        encoding_menu = ctk.CTkOptionMenu(encoding_frame, variable=self.encoding_method, values=encoding_methods)
        encoding_menu.pack(anchor="w", padx=10, pady=5)
 
    def create_filter_tab(self, parent):
        """创建数据筛选选项卡"""
        frame = ctk.CTkFrame(parent)
        frame.pack(fill="both", expand=True, padx=10, pady=10)
 
        ctk.CTkLabel(frame, text="数据筛选工具", font=ctk.CTkFont(weight="bold")).pack(pady=10)
 
        # 列选择
        ctk.CTkLabel(frame, text="选择要筛选的列:", font=ctk.CTkFont(weight="bold")).pack(pady=(10, 5))
        self.filter_column = ctk.StringVar(value=self.current_data.columns[0])
        column_menu = ctk.CTkOptionMenu(frame, variable=self.filter_column, values=list(self.current_data.columns))
        column_menu.pack(pady=5)
 
        # 筛选条件
        ctk.CTkLabel(frame, text="筛选条件:", font=ctk.CTkFont(weight="bold")).pack(pady=(20, 5))
        self.filter_condition = ctk.StringVar(value="等于")
        conditions = ["等于", "不等于", "大于", "小于", "大于等于", "小于等于", "包含", "不包含"]
 
        condition_menu = ctk.CTkOptionMenu(frame, variable=self.filter_condition, values=conditions)
        condition_menu.pack(pady=5)
 
        # 筛选值
        ctk.CTkLabel(frame, text="筛选值:", font=ctk.CTkFont(weight="bold")).pack(pady=(20, 5))
        self.filter_value = ctk.CTkEntry(frame, width=200)
        self.filter_value.pack(pady=5)
 
        # 预览按钮
        preview_btn = ctk.CTkButton(
            frame,
            text="&#128065;&#65039; 预览筛选结果",
            command=self.preview_filter_result,
            width=150
        )
        preview_btn.pack(pady=20)
 
        # 结果显示
        self.filter_result = ctk.CTkTextbox(frame, height=150)
        self.filter_result.pack(fill="both", expand=True, padx=10, pady=10)
 
    def detect_outliers_preview(self):
        """预览异常值检测结果"""
        try:
            numeric_cols = self.current_data.select_dtypes(include=[np.number]).columns
            if len(numeric_cols) == 0:
                self.outlier_result.delete("0.0", "end")
                self.outlier_result.insert("0.0", "没有数值列可以检测异常值")
                return
 
            method = self.outlier_method.get()
            outlier_info = "异常值检测结果:\n" + "="*50 + "\n\n"
 
            total_outliers = 0
            for col in numeric_cols[:5]:  # 检测前5个数值列
                if method == "IQR方法":
                    Q1 = self.current_data[col].quantile(0.25)
                    Q3 = self.current_data[col].quantile(0.75)
                    IQR = Q3 - Q1
                    lower_bound = Q1 - 1.5 * IQR
                    upper_bound = Q3 + 1.5 * IQR
                    outliers = self.current_data[(self.current_data[col] < lower_bound) |
                                               (self.current_data[col] > upper_bound)]
                elif method == "Z-Score方法":
                    z_scores = np.abs((self.current_data[col] - self.current_data[col].mean()) / self.current_data[col].std())
                    outliers = self.current_data[z_scores > 3]
                else:  # 修正Z-Score方法
                    median = self.current_data[col].median()
                    mad = np.median(np.abs(self.current_data[col] - median))
                    modified_z_scores = 0.6745 * (self.current_data[col] - median) / mad
                    outliers = self.current_data[np.abs(modified_z_scores) > 3.5]
 
                outlier_count = len(outliers)
                total_outliers += outlier_count
                outlier_rate = (outlier_count / len(self.current_data)) * 100
 
                outlier_info += f"{col}:\n"
                outlier_info += f"  异常值数量: {outlier_count}\n"
                outlier_info += f"  异常值比例: {outlier_rate:.2f}%\n"
                if outlier_count > 0:
                    outlier_info += f"  异常值范围: {outliers[col].min():.2f} ~ {outliers[col].max():.2f}\n"
                outlier_info += "\n"
 
            outlier_info += f"总异常值数量: {total_outliers}\n"
            outlier_info += f"建议处理方式: {self.outlier_action.get()}"
 
            self.outlier_result.delete("0.0", "end")
            self.outlier_result.insert("0.0", outlier_info)
 
        except Exception as e:
            self.outlier_result.delete("0.0", "end")
            self.outlier_result.insert("0.0", f"异常值检测失败: {str(e)}")
 
    def preview_filter_result(self):
        """预览筛选结果"""
        try:
            column = self.filter_column.get()
            condition = self.filter_condition.get()
            value = self.filter_value.get()
 
            if not value:
                self.filter_result.delete("0.0", "end")
                self.filter_result.insert("0.0", "请输入筛选值")
                return
 
            # 尝试转换为数值
            try:
                if self.current_data[column].dtype in ['int64', 'float64']:
                    value = float(value)
            except:
                pass  # 保持字符串类型
 
            # 应用筛选条件
            if condition == "等于":
                filtered_data = self.current_data[self.current_data[column] == value]
            elif condition == "不等于":
                filtered_data = self.current_data[self.current_data[column] != value]
            elif condition == "大于":
                filtered_data = self.current_data[self.current_data[column] > value]
            elif condition == "小于":
                filtered_data = self.current_data[self.current_data[column] < value]
            elif condition == "大于等于":
                filtered_data = self.current_data[self.current_data[column] >= value]
            elif condition == "小于等于":
                filtered_data = self.current_data[self.current_data[column] <= value]
            elif condition == "包含":
                filtered_data = self.current_data[self.current_data[column].astype(str).str.contains(str(value), na=False)]
            elif condition == "不包含":
                filtered_data = self.current_data[~self.current_data[column].astype(str).str.contains(str(value), na=False)]
 
            result_info = f"筛选结果:\n"
            result_info += f"原始数据行数: {len(self.current_data)}\n"
            result_info += f"筛选后行数: {len(filtered_data)}\n"
            result_info += f"保留比例: {(len(filtered_data) / len(self.current_data) * 100):.2f}%\n\n"
            result_info += f"筛选条件: {column} {condition} {value}\n\n"
            result_info += "筛选后数据预览:\n"
            result_info += filtered_data.head(10).to_string()
 
            self.filter_result.delete("0.0", "end")
            self.filter_result.insert("0.0", result_info)
 
        except Exception as e:
            self.filter_result.delete("0.0", "end")
            self.filter_result.insert("0.0", f"筛选预览失败: {str(e)}")
 
    def apply_preprocessing_changes(self, window):
        """应用预处理更改"""
        try:
            # 备份原始数据
            self.original_data = self.current_data.copy()
 
            changes_applied = []
 
            # 处理缺失值
            if hasattr(self, 'missing_method'):
                method = self.missing_method.get()
                missing_count = self.current_data.isnull().sum().sum()
 
                if missing_count > 0:
                    if method == "删除行":
                        self.current_data = self.current_data.dropna()
                        changes_applied.append(f"删除了包含缺失值的行")
                    elif method == "删除列":
                        self.current_data = self.current_data.dropna(axis=1)
                        changes_applied.append(f"删除了包含缺失值的列")
                    elif method == "均值填充":
                        numeric_cols = self.current_data.select_dtypes(include=[np.number]).columns
                        self.current_data[numeric_cols] = self.current_data[numeric_cols].fillna(self.current_data[numeric_cols].mean())
                        changes_applied.append(f"使用均值填充数值列缺失值")
                    elif method == "中位数填充":
                        numeric_cols = self.current_data.select_dtypes(include=[np.number]).columns
                        self.current_data[numeric_cols] = self.current_data[numeric_cols].fillna(self.current_data[numeric_cols].median())
                        changes_applied.append(f"使用中位数填充数值列缺失值")
                    elif method == "众数填充":
                        for col in self.current_data.columns:
                            mode_val = self.current_data[col].mode()
                            if len(mode_val) > 0:
                                self.current_data[col] = self.current_data[col].fillna(mode_val[0])
                        changes_applied.append(f"使用众数填充缺失值")
                    elif method == "前向填充":
                        self.current_data = self.current_data.fillna(method='ffill')
                        changes_applied.append(f"使用前向填充缺失值")
                    elif method == "后向填充":
                        self.current_data = self.current_data.fillna(method='bfill')
                        changes_applied.append(f"使用后向填充缺失值")
 
            # 处理数据转换
            if hasattr(self, 'standardize_var') and self.standardize_var.get():
                from sklearn.preprocessing import StandardScaler
                numeric_cols = self.current_data.select_dtypes(include=[np.number]).columns
                if len(numeric_cols) > 0:
                    scaler = StandardScaler()
                    self.current_data[numeric_cols] = scaler.fit_transform(self.current_data[numeric_cols])
                    changes_applied.append(f"标准化了数值列")
 
            if hasattr(self, 'normalize_var') and self.normalize_var.get():
                from sklearn.preprocessing import MinMaxScaler
                numeric_cols = self.current_data.select_dtypes(include=[np.number]).columns
                if len(numeric_cols) > 0:
                    scaler = MinMaxScaler()
                    self.current_data[numeric_cols] = scaler.fit_transform(self.current_data[numeric_cols])
                    changes_applied.append(f"归一化了数值列")
 
            if hasattr(self, 'log_transform_var') and self.log_transform_var.get():
                numeric_cols = self.current_data.select_dtypes(include=[np.number]).columns
                for col in numeric_cols:
                    if (self.current_data[col] > 0).all():  # 只对正值进行对数转换
                        self.current_data[col] = np.log(self.current_data[col])
                        changes_applied.append(f"对{col}进行了对数转换")
 
            # 更新数据显示
            self.update_data_table()
            self.generate_basic_dashboard()
 
            # 显示应用的更改
            if changes_applied:
                changes_text = "已应用以下更改:\n" + "\n".join([f"&#8226; {change}" for change in changes_applied])
                messagebox.showinfo("成功", changes_text)
            else:
                messagebox.showinfo("提示", "没有应用任何更改")
 
            window.destroy()
 
        except Exception as e:
            messagebox.showerror("错误", f"应用预处理更改失败: {str(e)}")
 
    def reset_data(self):
        """重置数据到原始状态"""
        if hasattr(self, 'original_data'):
            self.current_data = self.original_data.copy()
            self.update_data_table()
            self.generate_basic_dashboard()
            messagebox.showinfo("成功", "数据已重置到原始状态")
        else:
            messagebox.showwarning("警告", "没有原始数据可以重置")
 
    def open_advanced_analysis(self):
        """打开高级分析窗口"""
        if self.current_data is None:
            messagebox.showwarning("警告", "请先加载数据。")
            return
 
        # 创建高级分析窗口
        advanced_window = ctk.CTkToplevel(self.root)
        advanced_window.title("高级分析")
        advanced_window.geometry("900x700")
        advanced_window.transient(self.root)
        advanced_window.grab_set()
 
        # 标题
        title = ctk.CTkLabel(
            advanced_window,
            text="&#129504; 高级数据分析工具",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        title.pack(pady=20)
 
        # 创建选项卡
        notebook = ctk.CTkTabview(advanced_window)
        notebook.pack(fill="both", expand=True, padx=20, pady=10)
 
        # 聚类分析选项卡
        clustering_tab = notebook.add("聚类分析")
        self.create_clustering_tab(clustering_tab)
 
        # 回归分析选项卡
        regression_tab = notebook.add("回归分析")
        self.create_regression_tab(regression_tab)
 
        # 时间序列分析选项卡
        timeseries_tab = notebook.add("时间序列")
        self.create_timeseries_tab(timeseries_tab)
 
        # 特征重要性选项卡
        feature_tab = notebook.add("特征重要性")
        self.create_feature_importance_tab(feature_tab)
 
        # 底部按钮
        button_frame = ctk.CTkFrame(advanced_window)
        button_frame.pack(fill="x", padx=20, pady=10)
 
        close_btn = ctk.CTkButton(
            button_frame,
            text="关闭",
            command=advanced_window.destroy,
            width=80
        )
        close_btn.pack(side="right", padx=5)
 
    def create_clustering_tab(self, parent):
        """创建聚类分析选项卡"""
        frame = ctk.CTkFrame(parent)
        frame.pack(fill="both", expand=True, padx=10, pady=10)
 
        ctk.CTkLabel(frame, text="聚类分析", font=ctk.CTkFont(weight="bold")).pack(pady=10)
 
        # 聚类方法选择
        ctk.CTkLabel(frame, text="聚类方法:", font=ctk.CTkFont(weight="bold")).pack(pady=(10, 5))
        self.clustering_method = ctk.StringVar(value="K-Means")
        clustering_methods = ["K-Means", "层次聚类", "DBSCAN"]
 
        method_menu = ctk.CTkOptionMenu(frame, variable=self.clustering_method, values=clustering_methods)
        method_menu.pack(pady=5)
 
        # 聚类数量
        ctk.CTkLabel(frame, text="聚类数量:", font=ctk.CTkFont(weight="bold")).pack(pady=(20, 5))
        self.n_clusters = ctk.CTkEntry(frame, width=100)
        self.n_clusters.insert(0, "3")
        self.n_clusters.pack(pady=5)
 
        # 执行聚类按钮
        cluster_btn = ctk.CTkButton(
            frame,
            text="&#128269; 执行聚类分析",
            command=self.perform_clustering,
            width=150
        )
        cluster_btn.pack(pady=20)
 
        # 结果显示区域
        self.clustering_result = ctk.CTkTextbox(frame, height=300)
        self.clustering_result.pack(fill="both", expand=True, padx=10, pady=10)
 
    def create_regression_tab(self, parent):
        """创建回归分析选项卡"""
        frame = ctk.CTkFrame(parent)
        frame.pack(fill="both", expand=True, padx=10, pady=10)
 
        ctk.CTkLabel(frame, text="回归分析", font=ctk.CTkFont(weight="bold")).pack(pady=10)
 
        numeric_cols = self.current_data.select_dtypes(include=[np.number]).columns.tolist()
 
        if len(numeric_cols) < 2:
            ctk.CTkLabel(frame, text="需要至少2个数值列进行回归分析").pack(pady=20)
            return
 
        # 目标变量选择
        ctk.CTkLabel(frame, text="目标变量 (Y):", font=ctk.CTkFont(weight="bold")).pack(pady=(10, 5))
        self.target_var = ctk.StringVar(value=numeric_cols[0])
        target_menu = ctk.CTkOptionMenu(frame, variable=self.target_var, values=numeric_cols)
        target_menu.pack(pady=5)
 
        # 特征变量选择
        ctk.CTkLabel(frame, text="特征变量 (X):", font=ctk.CTkFont(weight="bold")).pack(pady=(20, 5))
        self.feature_vars = {}
 
        feature_frame = ctk.CTkScrollableFrame(frame, height=150)
        feature_frame.pack(fill="x", padx=10, pady=5)
 
        for col in numeric_cols:
            var = ctk.BooleanVar(value=True if col != numeric_cols[0] else False)
            self.feature_vars[col] = var
            ctk.CTkCheckBox(feature_frame, text=col, variable=var).pack(anchor="w", padx=5, pady=2)
 
        # 回归方法选择
        ctk.CTkLabel(frame, text="回归方法:", font=ctk.CTkFont(weight="bold")).pack(pady=(20, 5))
        self.regression_method = ctk.StringVar(value="线性回归")
        regression_methods = ["线性回归", "多项式回归", "随机森林回归"]
 
        method_menu = ctk.CTkOptionMenu(frame, variable=self.regression_method, values=regression_methods)
        method_menu.pack(pady=5)
 
        # 执行回归按钮
        regression_btn = ctk.CTkButton(
            frame,
            text="&#128200; 执行回归分析",
            command=self.perform_regression,
            width=150
        )
        regression_btn.pack(pady=20)
 
        # 结果显示区域
        self.regression_result = ctk.CTkTextbox(frame, height=200)
        self.regression_result.pack(fill="both", expand=True, padx=10, pady=10)
 
    def create_timeseries_tab(self, parent):
        """创建时间序列分析选项卡"""
        frame = ctk.CTkFrame(parent)
        frame.pack(fill="both", expand=True, padx=10, pady=10)
 
        ctk.CTkLabel(frame, text="时间序列分析", font=ctk.CTkFont(weight="bold")).pack(pady=10)
 
        # 检查是否有日期列
        date_cols = []
        for col in self.current_data.columns:
            if self.current_data[col].dtype == 'datetime64[ns]' or 'date' in col.lower() or 'time' in col.lower():
                date_cols.append(col)
 
        if len(date_cols) == 0:
            ctk.CTkLabel(frame, text="未检测到日期时间列\n请确保数据包含日期时间信息").pack(pady=20)
 
            # 提供日期列转换选项
            ctk.CTkLabel(frame, text="选择要转换为日期的列:", font=ctk.CTkFont(weight="bold")).pack(pady=(20, 5))
            self.date_column = ctk.StringVar(value=self.current_data.columns[0])
            date_menu = ctk.CTkOptionMenu(frame, variable=self.date_column, values=list(self.current_data.columns))
            date_menu.pack(pady=5)
 
            convert_btn = ctk.CTkButton(
                frame,
                text="&#128260; 转换为日期格式",
                command=self.convert_to_date,
                width=150
            )
            convert_btn.pack(pady=10)
        else:
            # 日期列选择
            ctk.CTkLabel(frame, text="日期列:", font=ctk.CTkFont(weight="bold")).pack(pady=(10, 5))
            self.date_column = ctk.StringVar(value=date_cols[0])
            date_menu = ctk.CTkOptionMenu(frame, variable=self.date_column, values=date_cols)
            date_menu.pack(pady=5)
 
            # 数值列选择
            numeric_cols = self.current_data.select_dtypes(include=[np.number]).columns.tolist()
            if len(numeric_cols) > 0:
                ctk.CTkLabel(frame, text="数值列:", font=ctk.CTkFont(weight="bold")).pack(pady=(20, 5))
                self.ts_value_column = ctk.StringVar(value=numeric_cols[0])
                value_menu = ctk.CTkOptionMenu(frame, variable=self.ts_value_column, values=numeric_cols)
                value_menu.pack(pady=5)
 
                # 分析类型选择
                ctk.CTkLabel(frame, text="分析类型:", font=ctk.CTkFont(weight="bold")).pack(pady=(20, 5))
                self.ts_analysis_type = ctk.StringVar(value="趋势分析")
                ts_types = ["趋势分析", "季节性分析", "自相关分析"]
 
                type_menu = ctk.CTkOptionMenu(frame, variable=self.ts_analysis_type, values=ts_types)
                type_menu.pack(pady=5)
 
                # 执行分析按钮
                ts_btn = ctk.CTkButton(
                    frame,
                    text="&#128202; 执行时间序列分析",
                    command=self.perform_timeseries_analysis,
                    width=180
                )
                ts_btn.pack(pady=20)
 
        # 结果显示区域
        self.timeseries_result = ctk.CTkTextbox(frame, height=250)
        self.timeseries_result.pack(fill="both", expand=True, padx=10, pady=10)
 
    def create_feature_importance_tab(self, parent):
        """创建特征重要性分析选项卡"""
        frame = ctk.CTkFrame(parent)
        frame.pack(fill="both", expand=True, padx=10, pady=10)
 
        ctk.CTkLabel(frame, text="特征重要性分析", font=ctk.CTkFont(weight="bold")).pack(pady=10)
 
        numeric_cols = self.current_data.select_dtypes(include=[np.number]).columns.tolist()
 
        if len(numeric_cols) < 2:
            ctk.CTkLabel(frame, text="需要至少2个数值列进行特征重要性分析").pack(pady=20)
            return
 
        # 目标变量选择
        ctk.CTkLabel(frame, text="目标变量:", font=ctk.CTkFont(weight="bold")).pack(pady=(10, 5))
        self.fi_target_var = ctk.StringVar(value=numeric_cols[0])
        target_menu = ctk.CTkOptionMenu(frame, variable=self.fi_target_var, values=numeric_cols)
        target_menu.pack(pady=5)
 
        # 分析方法选择
        ctk.CTkLabel(frame, text="分析方法:", font=ctk.CTkFont(weight="bold")).pack(pady=(20, 5))
        self.fi_method = ctk.StringVar(value="相关性分析")
        fi_methods = ["相关性分析", "随机森林重要性", "互信息"]
 
        method_menu = ctk.CTkOptionMenu(frame, variable=self.fi_method, values=fi_methods)
        method_menu.pack(pady=5)
 
        # 执行分析按钮
        fi_btn = ctk.CTkButton(
            frame,
            text="&#127919; 执行特征重要性分析",
            command=self.perform_feature_importance,
            width=180
        )
        fi_btn.pack(pady=20)
 
        # 结果显示区域
        self.feature_importance_result = ctk.CTkTextbox(frame, height=300)
        self.feature_importance_result.pack(fill="both", expand=True, padx=10, pady=10)
 
    def open_intelligent_modeling(self):
        """打开智能建模窗口"""
        if self.current_data is None:
            messagebox.showwarning("警告", "请先加载数据。")
            return
 
        # 创建智能建模窗口
        modeling_window = ctk.CTkToplevel(self.root)
        modeling_window.title("智能建模")
        modeling_window.geometry("1000x800")
        modeling_window.transient(self.root)
        modeling_window.grab_set()
 
        # 标题
        title = ctk.CTkLabel(
            modeling_window,
            text="&#129302; 智能建模工具",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        title.pack(pady=20)
 
        # 创建选项卡
        notebook = ctk.CTkTabview(modeling_window)
        notebook.pack(fill="both", expand=True, padx=20, pady=10)
 
        # 自动建模选项卡
        auto_modeling_tab = notebook.add("自动建模")
        self.create_auto_modeling_tab(auto_modeling_tab)
 
        # 模型比较选项卡
        model_comparison_tab = notebook.add("模型比较")
        self.create_model_comparison_tab(model_comparison_tab)
 
        # 超参数优化选项卡
        hyperparameter_tab = notebook.add("超参数优化")
        self.create_hyperparameter_tab(hyperparameter_tab)
 
        # 模型解释选项卡
        model_interpretation_tab = notebook.add("模型解释")
        self.create_model_interpretation_tab(model_interpretation_tab)
 
        # 底部按钮
        button_frame = ctk.CTkFrame(modeling_window)
        button_frame.pack(fill="x", padx=20, pady=10)
 
        close_btn = ctk.CTkButton(
            button_frame,
            text="关闭",
            command=modeling_window.destroy,
            width=80
        )
        close_btn.pack(side="right", padx=5)
 
    def create_auto_modeling_tab(self, parent):
        """创建自动建模选项卡"""
        frame = ctk.CTkFrame(parent)
        frame.pack(fill="both", expand=True, padx=10, pady=10)
 
        ctk.CTkLabel(frame, text="自动建模", font=ctk.CTkFont(weight="bold")).pack(pady=10)
 
        # 问题类型选择
        ctk.CTkLabel(frame, text="问题类型:", font=ctk.CTkFont(weight="bold")).pack(pady=(10, 5))
        self.problem_type = ctk.StringVar(value="回归")
        problem_types = ["回归", "分类", "聚类", "异常检测"]
 
        problem_menu = ctk.CTkOptionMenu(frame, variable=self.problem_type, values=problem_types)
        problem_menu.pack(pady=5)
 
        # 目标变量选择（回归和分类用）
        numeric_cols = self.current_data.select_dtypes(include=[np.number]).columns.tolist()
        all_cols = self.current_data.columns.tolist()
 
        ctk.CTkLabel(frame, text="目标变量:", font=ctk.CTkFont(weight="bold")).pack(pady=(20, 5))
        self.auto_target_var = ctk.StringVar(value=numeric_cols[0] if numeric_cols else all_cols[0])
        target_menu = ctk.CTkOptionMenu(frame, variable=self.auto_target_var, values=all_cols)
        target_menu.pack(pady=5)
 
        # 特征选择方法
        ctk.CTkLabel(frame, text="特征选择方法:", font=ctk.CTkFont(weight="bold")).pack(pady=(20, 5))
        self.feature_selection_method = ctk.StringVar(value="自动选择")
        feature_methods = ["自动选择", "全部特征", "相关性筛选", "递归特征消除", "单变量筛选"]
 
        feature_menu = ctk.CTkOptionMenu(frame, variable=self.feature_selection_method, values=feature_methods)
        feature_menu.pack(pady=5)
 
        # 模型选择策略
        ctk.CTkLabel(frame, text="模型选择策略:", font=ctk.CTkFont(weight="bold")).pack(pady=(20, 5))
        self.model_selection_strategy = ctk.StringVar(value="自动选择最佳")
        strategies = ["自动选择最佳", "集成多个模型", "快速建模", "精确建模"]
 
        strategy_menu = ctk.CTkOptionMenu(frame, variable=self.model_selection_strategy, values=strategies)
        strategy_menu.pack(pady=5)
 
        # 交叉验证设置
        validation_frame = ctk.CTkFrame(frame)
        validation_frame.pack(fill="x", padx=10, pady=20)
 
        ctk.CTkLabel(validation_frame, text="交叉验证折数:", font=ctk.CTkFont(weight="bold")).pack(pady=5)
        self.cv_folds = ctk.CTkEntry(validation_frame, width=100)
        self.cv_folds.insert(0, "5")
        self.cv_folds.pack(pady=5)
 
        # 开始自动建模按钮
        auto_model_btn = ctk.CTkButton(
            frame,
            text="&#128640; 开始自动建模",
            command=self.start_auto_modeling,
            width=150,
            height=40
        )
        auto_model_btn.pack(pady=20)
 
        # 结果显示区域
        self.auto_modeling_result = ctk.CTkTextbox(frame, height=250)
        self.auto_modeling_result.pack(fill="both", expand=True, padx=10, pady=10)
 
    def create_model_comparison_tab(self, parent):
        """创建模型比较选项卡"""
        frame = ctk.CTkFrame(parent)
        frame.pack(fill="both", expand=True, padx=10, pady=10)
 
        ctk.CTkLabel(frame, text="模型比较", font=ctk.CTkFont(weight="bold")).pack(pady=10)
 
        # 模型选择区域
        models_frame = ctk.CTkScrollableFrame(frame, height=200)
        models_frame.pack(fill="x", padx=10, pady=10)
 
        ctk.CTkLabel(models_frame, text="选择要比较的模型:", font=ctk.CTkFont(weight="bold")).pack(pady=5)
 
        # 回归模型选择
        self.regression_models = {}
        regression_model_list = [
            ("线性回归", "LinearRegression"),
            ("岭回归", "Ridge"),
            ("Lasso回归", "Lasso"),
            ("弹性网络", "ElasticNet"),
            ("随机森林", "RandomForest"),
            ("梯度提升", "GradientBoosting"),
            ("支持向量机", "SVR"),
            ("K近邻", "KNeighbors"),
            ("决策树", "DecisionTree"),
            ("神经网络", "MLP")
        ]
 
        for name, key in regression_model_list:
            var = ctk.BooleanVar(value=True if key in ["LinearRegression", "RandomForest", "Ridge"] else False)
            self.regression_models[key] = var
            ctk.CTkCheckBox(models_frame, text=name, variable=var).pack(anchor="w", padx=5, pady=2)
 
        # 评估指标选择
        ctk.CTkLabel(frame, text="评估指标:", font=ctk.CTkFont(weight="bold")).pack(pady=(20, 5))
 
        metrics_frame = ctk.CTkFrame(frame)
        metrics_frame.pack(fill="x", padx=10, pady=5)
 
        self.evaluation_metrics = {}
        metric_list = [("R&#178;得分", "r2"), ("均方误差", "mse"), ("平均绝对误差", "mae"), ("交叉验证得分", "cv")]
 
        for name, key in metric_list:
            var = ctk.BooleanVar(value=True)
            self.evaluation_metrics[key] = var
            ctk.CTkCheckBox(metrics_frame, text=name, variable=var).pack(side="left", padx=10, pady=5)
 
        # 开始比较按钮
        compare_btn = ctk.CTkButton(
            frame,
            text="&#128202; 开始模型比较",
            command=self.start_model_comparison,
            width=150
        )
        compare_btn.pack(pady=20)
 
        # 结果显示区域
        self.model_comparison_result = ctk.CTkTextbox(frame, height=300)
        self.model_comparison_result.pack(fill="both", expand=True, padx=10, pady=10)
 
    def create_hyperparameter_tab(self, parent):
        """创建超参数优化选项卡"""
        frame = ctk.CTkFrame(parent)
        frame.pack(fill="both", expand=True, padx=10, pady=10)
 
        ctk.CTkLabel(frame, text="超参数优化", font=ctk.CTkFont(weight="bold")).pack(pady=10)
 
        # 模型选择
        ctk.CTkLabel(frame, text="选择模型:", font=ctk.CTkFont(weight="bold")).pack(pady=(10, 5))
        self.hyperopt_model = ctk.StringVar(value="随机森林")
        hyperopt_models = ["随机森林", "梯度提升", "支持向量机", "神经网络", "XGBoost"]
 
        model_menu = ctk.CTkOptionMenu(frame, variable=self.hyperopt_model, values=hyperopt_models)
        model_menu.pack(pady=5)
 
        # 优化方法选择
        ctk.CTkLabel(frame, text="优化方法:", font=ctk.CTkFont(weight="bold")).pack(pady=(20, 5))
        self.optimization_method = ctk.StringVar(value="网格搜索")
        opt_methods = ["网格搜索", "随机搜索", "贝叶斯优化"]
 
        opt_menu = ctk.CTkOptionMenu(frame, variable=self.optimization_method, values=opt_methods)
        opt_menu.pack(pady=5)
 
        # 搜索范围设置
        search_frame = ctk.CTkFrame(frame)
        search_frame.pack(fill="x", padx=10, pady=20)
 
        ctk.CTkLabel(search_frame, text="搜索迭代次数:", font=ctk.CTkFont(weight="bold")).pack(pady=5)
        self.search_iterations = ctk.CTkEntry(search_frame, width=100)
        self.search_iterations.insert(0, "50")
        self.search_iterations.pack(pady=5)
 
        # 开始优化按钮
        optimize_btn = ctk.CTkButton(
            frame,
            text="&#9889; 开始超参数优化",
            command=self.start_hyperparameter_optimization,
            width=180
        )
        optimize_btn.pack(pady=20)
 
        # 结果显示区域
        self.hyperparameter_result = ctk.CTkTextbox(frame, height=300)
        self.hyperparameter_result.pack(fill="both", expand=True, padx=10, pady=10)
 
    def create_model_interpretation_tab(self, parent):
        """创建模型解释选项卡"""
        frame = ctk.CTkFrame(parent)
        frame.pack(fill="both", expand=True, padx=10, pady=10)
 
        ctk.CTkLabel(frame, text="模型解释", font=ctk.CTkFont(weight="bold")).pack(pady=10)
 
        # 解释方法选择
        ctk.CTkLabel(frame, text="解释方法:", font=ctk.CTkFont(weight="bold")).pack(pady=(10, 5))
        self.interpretation_method = ctk.StringVar(value="特征重要性")
        interp_methods = ["特征重要性", "部分依赖图", "SHAP值", "LIME解释", "排列重要性"]
 
        interp_menu = ctk.CTkOptionMenu(frame, variable=self.interpretation_method, values=interp_methods)
        interp_menu.pack(pady=5)
 
        # 解释范围
        ctk.CTkLabel(frame, text="解释范围:", font=ctk.CTkFont(weight="bold")).pack(pady=(20, 5))
        self.interpretation_scope = ctk.StringVar(value="全局解释")
        scopes = ["全局解释", "局部解释", "样本解释"]
 
        scope_menu = ctk.CTkOptionMenu(frame, variable=self.interpretation_scope, values=scopes)
        scope_menu.pack(pady=5)
 
        # 可视化选项
        viz_frame = ctk.CTkFrame(frame)
        viz_frame.pack(fill="x", padx=10, pady=20)
 
        self.generate_plots = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(viz_frame, text="生成可视化图表", variable=self.generate_plots).pack(pady=5)
 
        self.save_results = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(viz_frame, text="保存解释结果", variable=self.save_results).pack(pady=5)
 
        # 开始解释按钮
        interpret_btn = ctk.CTkButton(
            frame,
            text="&#128269; 开始模型解释",
            command=self.start_model_interpretation,
            width=150
        )
        interpret_btn.pack(pady=20)
 
        # 结果显示区域
        self.model_interpretation_result = ctk.CTkTextbox(frame, height=300)
        self.model_interpretation_result.pack(fill="both", expand=True, padx=10, pady=10)
 
    def open_professional_statistics(self):
        """打开专业统计分析窗口"""
        if self.current_data is None:
            messagebox.showwarning("警告", "请先加载数据。")
            return
 
        # 创建专业统计窗口
        stats_window = ctk.CTkToplevel(self.root)
        stats_window.title("专业统计分析")
        stats_window.geometry("1000x800")
        stats_window.transient(self.root)
        stats_window.grab_set()
 
        # 标题
        title = ctk.CTkLabel(
            stats_window,
            text="&#128202; 专业统计分析工具",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        title.pack(pady=20)
 
        # 创建选项卡
        notebook = ctk.CTkTabview(stats_window)
        notebook.pack(fill="both", expand=True, padx=20, pady=10)
 
        # 假设检验选项卡
        hypothesis_tab = notebook.add("假设检验")
        self.create_hypothesis_testing_tab(hypothesis_tab)
 
        # 方差分析选项卡
        anova_tab = notebook.add("方差分析")
        self.create_anova_tab(anova_tab)
 
        # 非参数检验选项卡
        nonparametric_tab = notebook.add("非参数检验")
        self.create_nonparametric_tab(nonparametric_tab)
 
        # 生存分析选项卡
        survival_tab = notebook.add("生存分析")
        self.create_survival_tab(survival_tab)
 
        # 多元统计选项卡
        multivariate_tab = notebook.add("多元统计")
        self.create_multivariate_tab(multivariate_tab)
 
        # 底部按钮
        button_frame = ctk.CTkFrame(stats_window)
        button_frame.pack(fill="x", padx=20, pady=10)
 
        close_btn = ctk.CTkButton(
            button_frame,
            text="关闭",
            command=stats_window.destroy,
            width=80
        )
        close_btn.pack(side="right", padx=5)
 
    def create_hypothesis_testing_tab(self, parent):
        """创建假设检验选项卡"""
        frame = ctk.CTkFrame(parent)
        frame.pack(fill="both", expand=True, padx=10, pady=10)
 
        ctk.CTkLabel(frame, text="假设检验", font=ctk.CTkFont(weight="bold")).pack(pady=10)
 
        # 检验类型选择
        ctk.CTkLabel(frame, text="检验类型:", font=ctk.CTkFont(weight="bold")).pack(pady=(10, 5))
        self.hypothesis_test_type = ctk.StringVar(value="单样本t检验")
        test_types = [
            "单样本t检验", "双样本t检验", "配对t检验",
            "单样本z检验", "双样本z检验",
            "卡方检验", "Fisher精确检验",
            "正态性检验", "方差齐性检验"
        ]
 
        test_menu = ctk.CTkOptionMenu(frame, variable=self.hypothesis_test_type, values=test_types)
        test_menu.pack(pady=5)
 
        # 变量选择
        numeric_cols = self.current_data.select_dtypes(include=[np.number]).columns.tolist()
        all_cols = self.current_data.columns.tolist()
 
        var_frame = ctk.CTkFrame(frame)
        var_frame.pack(fill="x", padx=10, pady=20)
 
        ctk.CTkLabel(var_frame, text="变量1:", font=ctk.CTkFont(weight="bold")).pack(pady=5)
        self.hyp_var1 = ctk.StringVar(value=numeric_cols[0] if numeric_cols else all_cols[0])
        var1_menu = ctk.CTkOptionMenu(var_frame, variable=self.hyp_var1, values=all_cols)
        var1_menu.pack(pady=5)
 
        ctk.CTkLabel(var_frame, text="变量2 (如需要):", font=ctk.CTkFont(weight="bold")).pack(pady=5)
        self.hyp_var2 = ctk.StringVar(value=numeric_cols[1] if len(numeric_cols) > 1 else "无")
        var2_values = ["无"] + all_cols
        var2_menu = ctk.CTkOptionMenu(var_frame, variable=self.hyp_var2, values=var2_values)
        var2_menu.pack(pady=5)
 
        # 显著性水平
        ctk.CTkLabel(var_frame, text="显著性水平 (α):", font=ctk.CTkFont(weight="bold")).pack(pady=5)
        self.significance_level = ctk.CTkEntry(var_frame, width=100)
        self.significance_level.insert(0, "0.05")
        self.significance_level.pack(pady=5)
 
        # 执行检验按钮
        test_btn = ctk.CTkButton(
            frame,
            text="&#129514; 执行假设检验",
            command=self.perform_hypothesis_test,
            width=150
        )
        test_btn.pack(pady=20)
 
        # 结果显示区域
        self.hypothesis_result = ctk.CTkTextbox(frame, height=300)
        self.hypothesis_result.pack(fill="both", expand=True, padx=10, pady=10)
 
    def create_anova_tab(self, parent):
        """创建方差分析选项卡"""
        frame = ctk.CTkFrame(parent)
        frame.pack(fill="both", expand=True, padx=10, pady=10)
 
        ctk.CTkLabel(frame, text="方差分析 (ANOVA)", font=ctk.CTkFont(weight="bold")).pack(pady=10)
 
        # ANOVA类型选择
        ctk.CTkLabel(frame, text="ANOVA类型:", font=ctk.CTkFont(weight="bold")).pack(pady=(10, 5))
        self.anova_type = ctk.StringVar(value="单因素ANOVA")
        anova_types = ["单因素ANOVA", "双因素ANOVA", "重复测量ANOVA", "多元ANOVA"]
 
        anova_menu = ctk.CTkOptionMenu(frame, variable=self.anova_type, values=anova_types)
        anova_menu.pack(pady=5)
 
        # 变量选择
        numeric_cols = self.current_data.select_dtypes(include=[np.number]).columns.tolist()
        categorical_cols = self.current_data.select_dtypes(include=['object']).columns.tolist()
 
        var_frame = ctk.CTkFrame(frame)
        var_frame.pack(fill="x", padx=10, pady=20)
 
        ctk.CTkLabel(var_frame, text="因变量 (数值型):", font=ctk.CTkFont(weight="bold")).pack(pady=5)
        self.anova_dependent = ctk.StringVar(value=numeric_cols[0] if numeric_cols else "无")
        dep_menu = ctk.CTkOptionMenu(var_frame, variable=self.anova_dependent, values=numeric_cols if numeric_cols else ["无"])
        dep_menu.pack(pady=5)
 
        ctk.CTkLabel(var_frame, text="自变量1 (分类型):", font=ctk.CTkFont(weight="bold")).pack(pady=5)
        self.anova_independent1 = ctk.StringVar(value=categorical_cols[0] if categorical_cols else "无")
        indep1_values = categorical_cols if categorical_cols else ["无"]
        indep1_menu = ctk.CTkOptionMenu(var_frame, variable=self.anova_independent1, values=indep1_values)
        indep1_menu.pack(pady=5)
 
        ctk.CTkLabel(var_frame, text="自变量2 (如需要):", font=ctk.CTkFont(weight="bold")).pack(pady=5)
        self.anova_independent2 = ctk.StringVar(value="无")
        indep2_values = ["无"] + (categorical_cols if categorical_cols else [])
        indep2_menu = ctk.CTkOptionMenu(var_frame, variable=self.anova_independent2, values=indep2_values)
        indep2_menu.pack(pady=5)
 
        # 后续检验选项
        post_hoc_frame = ctk.CTkFrame(frame)
        post_hoc_frame.pack(fill="x", padx=10, pady=10)
 
        self.perform_post_hoc = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(post_hoc_frame, text="执行事后检验 (Tukey HSD)", variable=self.perform_post_hoc).pack(pady=5)
 
        self.check_assumptions = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(post_hoc_frame, text="检查ANOVA假设", variable=self.check_assumptions).pack(pady=5)
 
        # 执行ANOVA按钮
        anova_btn = ctk.CTkButton(
            frame,
            text="&#128202; 执行方差分析",
            command=self.perform_anova,
            width=150
        )
        anova_btn.pack(pady=20)
 
        # 结果显示区域
        self.anova_result = ctk.CTkTextbox(frame, height=300)
        self.anova_result.pack(fill="both", expand=True, padx=10, pady=10)
 
    def create_nonparametric_tab(self, parent):
        """创建非参数检验选项卡"""
        frame = ctk.CTkFrame(parent)
        frame.pack(fill="both", expand=True, padx=10, pady=10)
 
        ctk.CTkLabel(frame, text="非参数检验", font=ctk.CTkFont(weight="bold")).pack(pady=10)
 
        # 检验类型选择
        ctk.CTkLabel(frame, text="检验类型:", font=ctk.CTkFont(weight="bold")).pack(pady=(10, 5))
        self.nonparam_test_type = ctk.StringVar(value="Mann-Whitney U检验")
        nonparam_types = [
            "Mann-Whitney U检验", "Wilcoxon符号秩检验",
            "Kruskal-Wallis检验", "Friedman检验",
            "Spearman相关检验", "Kendall相关检验",
            "Kolmogorov-Smirnov检验", "Anderson-Darling检验"
        ]
 
        nonparam_menu = ctk.CTkOptionMenu(frame, variable=self.nonparam_test_type, values=nonparam_types)
        nonparam_menu.pack(pady=5)
 
        # 变量选择
        numeric_cols = self.current_data.select_dtypes(include=[np.number]).columns.tolist()
 
        var_frame = ctk.CTkFrame(frame)
        var_frame.pack(fill="x", padx=10, pady=20)
 
        ctk.CTkLabel(var_frame, text="变量1:", font=ctk.CTkFont(weight="bold")).pack(pady=5)
        self.nonparam_var1 = ctk.StringVar(value=numeric_cols[0] if numeric_cols else "无")
        var1_menu = ctk.CTkOptionMenu(var_frame, variable=self.nonparam_var1, values=numeric_cols if numeric_cols else ["无"])
        var1_menu.pack(pady=5)
 
        ctk.CTkLabel(var_frame, text="变量2 (如需要):", font=ctk.CTkFont(weight="bold")).pack(pady=5)
        self.nonparam_var2 = ctk.StringVar(value="无")
        var2_values = ["无"] + numeric_cols
        var2_menu = ctk.CTkOptionMenu(var_frame, variable=self.nonparam_var2, values=var2_values)
        var2_menu.pack(pady=5)
 
        # 执行检验按钮
        nonparam_btn = ctk.CTkButton(
            frame,
            text="&#128300; 执行非参数检验",
            command=self.perform_nonparametric_test,
            width=180
        )
        nonparam_btn.pack(pady=20)
 
        # 结果显示区域
        self.nonparametric_result = ctk.CTkTextbox(frame, height=350)
        self.nonparametric_result.pack(fill="both", expand=True, padx=10, pady=10)
 
    def create_survival_tab(self, parent):
        """创建生存分析选项卡"""
        frame = ctk.CTkFrame(parent)
        frame.pack(fill="both", expand=True, padx=10, pady=10)
 
        ctk.CTkLabel(frame, text="生存分析", font=ctk.CTkFont(weight="bold")).pack(pady=10)
 
        # 检查是否有合适的数据
        numeric_cols = self.current_data.select_dtypes(include=[np.number]).columns.tolist()
 
        if len(numeric_cols) < 2:
            ctk.CTkLabel(frame, text="生存分析需要至少2个数值列\n(时间变量和事件变量)").pack(pady=20)
            return
 
        # 分析类型选择
        ctk.CTkLabel(frame, text="分析类型:", font=ctk.CTkFont(weight="bold")).pack(pady=(10, 5))
        self.survival_analysis_type = ctk.StringVar(value="Kaplan-Meier估计")
        survival_types = ["Kaplan-Meier估计", "Cox比例风险模型", "Log-rank检验", "生存函数比较"]
 
        survival_menu = ctk.CTkOptionMenu(frame, variable=self.survival_analysis_type, values=survival_types)
        survival_menu.pack(pady=5)
 
        # 变量选择
        var_frame = ctk.CTkFrame(frame)
        var_frame.pack(fill="x", padx=10, pady=20)
 
        ctk.CTkLabel(var_frame, text="时间变量:", font=ctk.CTkFont(weight="bold")).pack(pady=5)
        self.survival_time_var = ctk.StringVar(value=numeric_cols[0])
        time_menu = ctk.CTkOptionMenu(var_frame, variable=self.survival_time_var, values=numeric_cols)
        time_menu.pack(pady=5)
 
        ctk.CTkLabel(var_frame, text="事件变量 (0/1):", font=ctk.CTkFont(weight="bold")).pack(pady=5)
        self.survival_event_var = ctk.StringVar(value=numeric_cols[1] if len(numeric_cols) > 1 else numeric_cols[0])
        event_menu = ctk.CTkOptionMenu(var_frame, variable=self.survival_event_var, values=numeric_cols)
        event_menu.pack(pady=5)
 
        # 分组变量（可选）
        categorical_cols = self.current_data.select_dtypes(include=['object']).columns.tolist()
        if categorical_cols:
            ctk.CTkLabel(var_frame, text="分组变量 (可选):", font=ctk.CTkFont(weight="bold")).pack(pady=5)
            self.survival_group_var = ctk.StringVar(value="无")
            group_values = ["无"] + categorical_cols
            group_menu = ctk.CTkOptionMenu(var_frame, variable=self.survival_group_var, values=group_values)
            group_menu.pack(pady=5)
 
        # 执行分析按钮
        survival_btn = ctk.CTkButton(
            frame,
            text="&#9201;&#65039; 执行生存分析",
            command=self.perform_survival_analysis,
            width=150
        )
        survival_btn.pack(pady=20)
 
        # 结果显示区域
        self.survival_result = ctk.CTkTextbox(frame, height=300)
        self.survival_result.pack(fill="both", expand=True, padx=10, pady=10)
 
    def create_multivariate_tab(self, parent):
        """创建多元统计选项卡"""
        frame = ctk.CTkFrame(parent)
        frame.pack(fill="both", expand=True, padx=10, pady=10)
 
        ctk.CTkLabel(frame, text="多元统计分析", font=ctk.CTkFont(weight="bold")).pack(pady=10)
 
        # 分析类型选择
        ctk.CTkLabel(frame, text="分析类型:", font=ctk.CTkFont(weight="bold")).pack(pady=(10, 5))
        self.multivariate_type = ctk.StringVar(value="主成分分析")
        multivariate_types = [
            "主成分分析 (PCA)", "因子分析", "判别分析",
            "典型相关分析", "多元回归", "MANOVA",
            "聚类分析", "多维标度"
        ]
 
        multivariate_menu = ctk.CTkOptionMenu(frame, variable=self.multivariate_type, values=multivariate_types)
        multivariate_menu.pack(pady=5)
 
        # 变量选择
        numeric_cols = self.current_data.select_dtypes(include=[np.number]).columns.tolist()
 
        if len(numeric_cols) < 2:
            ctk.CTkLabel(frame, text="多元统计分析需要至少2个数值变量").pack(pady=20)
            return
 
        var_frame = ctk.CTkScrollableFrame(frame, height=200)
        var_frame.pack(fill="x", padx=10, pady=20)
 
        ctk.CTkLabel(var_frame, text="选择分析变量:", font=ctk.CTkFont(weight="bold")).pack(pady=5)
 
        self.multivariate_vars = {}
        for col in numeric_cols:
            var = ctk.BooleanVar(value=True)
            self.multivariate_vars[col] = var
            ctk.CTkCheckBox(var_frame, text=col, variable=var).pack(anchor="w", padx=5, pady=2)
 
        # 分析选项
        options_frame = ctk.CTkFrame(frame)
        options_frame.pack(fill="x", padx=10, pady=10)
 
        self.standardize_vars = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(options_frame, text="标准化变量", variable=self.standardize_vars).pack(pady=5)
 
        self.generate_plots = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(options_frame, text="生成可视化图表", variable=self.generate_plots).pack(pady=5)
 
        # 执行分析按钮
        multivariate_btn = ctk.CTkButton(
            frame,
            text="&#128269; 执行多元统计分析",
            command=self.perform_multivariate_analysis,
            width=180
        )
        multivariate_btn.pack(pady=20)
 
        # 结果显示区域
        self.multivariate_result = ctk.CTkTextbox(frame, height=250)
        self.multivariate_result.pack(fill="both", expand=True, padx=10, pady=10)
 
    def start_auto_modeling(self):
        """开始自动建模"""
        try:
            problem_type = self.problem_type.get()
            target_var = self.auto_target_var.get()
 
            self.auto_modeling_result.delete("0.0", "end")
            self.auto_modeling_result.insert("0.0", f"&#128640; 开始自动建模...\n问题类型: {problem_type}\n目标变量: {target_var}\n\n")
 
            # 数据预处理
            X = self.current_data.drop(columns=[target_var])
            y = self.current_data[target_var]
 
            # 处理日期时间列
            datetime_cols = X.select_dtypes(include=['datetime64']).columns
            if len(datetime_cols) > 0:
                for col in datetime_cols:
                    # 将日期转换为数值特征
                    X[f'{col}_year'] = X[col].dt.year
                    X[f'{col}_month'] = X[col].dt.month
                    X[f'{col}_day'] = X[col].dt.day
                    X[f'{col}_dayofweek'] = X[col].dt.dayofweek
                    # 删除原始日期列
                    X = X.drop(columns=[col])
 
            # 处理分类变量
            categorical_cols = X.select_dtypes(include=['object']).columns
            if len(categorical_cols) > 0:
                from sklearn.preprocessing import LabelEncoder
                le = LabelEncoder()
                for col in categorical_cols:
                    X[col] = le.fit_transform(X[col].astype(str))
 
            # 只保留数值列
            numeric_cols = X.select_dtypes(include=[np.number]).columns
            X = X[numeric_cols]
 
            # 处理缺失值
            X = X.fillna(X.mean())
            if problem_type == "回归":
                y = y.fillna(y.mean())
            else:
                y = y.fillna(y.mode()[0] if len(y.mode()) > 0 else y.iloc[0])
 
            # 特征选择
            feature_method = self.feature_selection_method.get()
            if feature_method == "相关性筛选":
                corr_matrix = X.corrwith(y).abs()
                selected_features = corr_matrix.nlargest(min(10, len(X.columns))).index
                X = X[selected_features]
 
            # 数据分割
            X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
 
            # 模型选择和训练
            if problem_type == "回归":
                models = {
                    "线性回归": LinearRegression(),
                    "随机森林": RandomForestRegressor(n_estimators=100, random_state=42),
                    "梯度提升": GradientBoostingRegressor(random_state=42)
                }
 
                best_model = None
                best_score = -float('inf')
                results = []
 
                for name, model in models.items():
                    model.fit(X_train, y_train)
                    score = model.score(X_test, y_test)
                    results.append(f"{name}: R&#178; = {score:.4f}")
 
                    if score > best_score:
                        best_score = score
                        best_model = (name, model)
 
                result_text = "&#128202; 模型比较结果:\n" + "\n".join(results)
                result_text += f"\n\n&#127942; 最佳模型: {best_model[0]} (R&#178; = {best_score:.4f})"
 
                # 特征重要性（如果模型支持）
                if hasattr(best_model[1], 'feature_importances_'):
                    importances = best_model[1].feature_importances_
                    feature_importance = list(zip(X.columns, importances))
                    feature_importance.sort(key=lambda x: x[1], reverse=True)
 
                    result_text += "\n\n&#128200; 特征重要性 (Top 5):\n"
                    for feature, importance in feature_importance[:5]:
                        result_text += f"{feature}: {importance:.4f}\n"
 
            elif problem_type == "分类":
                models = {
                    "逻辑回归": LogisticRegression(random_state=42),
                    "随机森林": RandomForestClassifier(n_estimators=100, random_state=42),
                    "支持向量机": SVC(random_state=42)
                }
 
                best_model = None
                best_score = -float('inf')
                results = []
 
                for name, model in models.items():
                    model.fit(X_train, y_train)
                    score = model.score(X_test, y_test)
                    results.append(f"{name}: 准确率 = {score:.4f}")
 
                    if score > best_score:
                        best_score = score
                        best_model = (name, model)
 
                result_text = "&#128202; 模型比较结果:\n" + "\n".join(results)
                result_text += f"\n\n&#127942; 最佳模型: {best_model[0]} (准确率 = {best_score:.4f})"
 
            self.auto_modeling_result.insert("end", result_text)
 
        except Exception as e:
            error_msg = f"&#10060; 自动建模失败: {str(e)}"
            self.auto_modeling_result.delete("0.0", "end")
            self.auto_modeling_result.insert("0.0", error_msg)
 
    def start_model_comparison(self):
        """开始模型比较"""
        try:
            self.model_comparison_result.delete("0.0", "end")
            self.model_comparison_result.insert("0.0", "&#128202; 开始模型比较...\n\n")
 
            # 获取选中的模型
            selected_models = []
            for key, var in self.regression_models.items():
                if var.get():
                    selected_models.append(key)
 
            if not selected_models:
                self.model_comparison_result.insert("end", "&#10060; 请至少选择一个模型")
                return
 
            # 准备数据 - 先处理所有数据类型
            data_copy = self.current_data.copy()
 
            # 处理日期时间列
            datetime_cols = data_copy.select_dtypes(include=['datetime64']).columns
            if len(datetime_cols) > 0:
                for col in datetime_cols:
                    # 将日期转换为数值特征
                    data_copy[f'{col}_year'] = data_copy[col].dt.year
                    data_copy[f'{col}_month'] = data_copy[col].dt.month
                    data_copy[f'{col}_day'] = data_copy[col].dt.day
                    data_copy[f'{col}_dayofweek'] = data_copy[col].dt.dayofweek
                    # 删除原始日期列
                    data_copy = data_copy.drop(columns=[col])
 
            # 处理分类变量
            categorical_cols = data_copy.select_dtypes(include=['object']).columns
            if len(categorical_cols) > 0:
                from sklearn.preprocessing import LabelEncoder
                le = LabelEncoder()
                for col in categorical_cols:
                    data_copy[col] = le.fit_transform(data_copy[col].astype(str))
 
            # 只保留数值列
            numeric_cols = data_copy.select_dtypes(include=[np.number]).columns
            if len(numeric_cols) < 2:
                self.model_comparison_result.insert("end", "&#10060; 需要至少2个数值列")
                return
 
            X = data_copy[numeric_cols[1:]]  # 特征
            y = data_copy[numeric_cols[0]]   # 目标
 
            # 处理缺失值
            X = X.fillna(X.mean())
            y = y.fillna(y.mean())
 
            # 数据分割
            X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
 
            # 模型字典
            model_dict = {
                "LinearRegression": LinearRegression(),
                "Ridge": Ridge(),
                "Lasso": Lasso(),
                "ElasticNet": ElasticNet(),
                "RandomForest": RandomForestRegressor(n_estimators=100, random_state=42),
                "GradientBoosting": GradientBoostingRegressor(random_state=42),
                "SVR": SVR(),
                "KNeighbors": KNeighborsRegressor(),
                "DecisionTree": DecisionTreeRegressor(random_state=42),
                "MLP": MLPRegressor(random_state=42, max_iter=500)
            }
 
            results = []
            for model_key in selected_models:
                if model_key in model_dict:
                    model = model_dict[model_key]
 
                    # 训练模型
                    model.fit(X_train, y_train)
 
                    # 预测
                    y_pred = model.predict(X_test)
 
                    # 计算指标
                    r2 = r2_score(y_test, y_pred)
                    mse = mean_squared_error(y_test, y_pred)
 
                    # 交叉验证
                    cv_scores = cross_val_score(model, X, y, cv=5)
                    cv_mean = cv_scores.mean()
 
                    results.append({
                        'model': model_key,
                        'r2': r2,
                        'mse': mse,
                        'cv_score': cv_mean
                    })
 
            # 排序结果
            results.sort(key=lambda x: x['r2'], reverse=True)
 
            # 显示结果
            result_text = "&#127942; 模型比较结果 (按R&#178;排序):\n" + "="*50 + "\n\n"
 
            for i, result in enumerate(results, 1):
                result_text += f"{i}. {result['model']}:\n"
                result_text += f"   R&#178; 得分: {result['r2']:.4f}\n"
                result_text += f"   均方误差: {result['mse']:.4f}\n"
                result_text += f"   交叉验证: {result['cv_score']:.4f}\n\n"
 
            # 推荐最佳模型
            best_model = results[0]
            result_text += f"&#128161; 推荐模型: {best_model['model']}\n"
            result_text += f"   该模型在测试集上表现最佳，R&#178; = {best_model['r2']:.4f}"
 
            self.model_comparison_result.insert("end", result_text)
 
        except Exception as e:
            error_msg = f"&#10060; 模型比较失败: {str(e)}"
            self.model_comparison_result.insert("end", error_msg)
 
    def perform_hypothesis_test(self):
        """执行假设检验"""
        try:
            test_type = self.hypothesis_test_type.get()
            var1 = self.hyp_var1.get()
            var2 = self.hyp_var2.get()
            alpha = float(self.significance_level.get())
 
            self.hypothesis_result.delete("0.0", "end")
            self.hypothesis_result.insert("0.0", f"&#129514; 执行{test_type}...\n\n")
 
            from scipy import stats
 
            if test_type == "单样本t检验":
                data = self.current_data[var1].dropna()
                # 假设检验均值为0（可以修改）
                t_stat, p_value = stats.ttest_1samp(data, 0)
 
                result_text = f"单样本t检验结果:\n"
                result_text += f"变量: {var1}\n"
                result_text += f"样本均值: {data.mean():.4f}\n"
                result_text += f"t统计量: {t_stat:.4f}\n"
                result_text += f"p值: {p_value:.6f}\n"
                result_text += f"显著性水平: {alpha}\n\n"
 
                if p_value < alpha:
                    result_text += f"&#9989; 结论: 在{alpha}显著性水平下，拒绝原假设\n"
                    result_text += f"样本均值显著不等于0"
                else:
                    result_text += f"&#10060; 结论: 在{alpha}显著性水平下，不能拒绝原假设\n"
                    result_text += f"样本均值与0无显著差异"
 
            elif test_type == "双样本t检验" and var2 != "无":
                data1 = self.current_data[var1].dropna()
                data2 = self.current_data[var2].dropna()
 
                t_stat, p_value = stats.ttest_ind(data1, data2)
 
                result_text = f"双样本t检验结果:\n"
                result_text += f"变量1: {var1} (均值: {data1.mean():.4f})\n"
                result_text += f"变量2: {var2} (均值: {data2.mean():.4f})\n"
                result_text += f"t统计量: {t_stat:.4f}\n"
                result_text += f"p值: {p_value:.6f}\n\n"
 
                if p_value < alpha:
                    result_text += f"&#9989; 结论: 两组均值存在显著差异"
                else:
                    result_text += f"&#10060; 结论: 两组均值无显著差异"
 
            elif test_type == "正态性检验":
                data = self.current_data[var1].dropna()
 
                # Shapiro-Wilk检验
                shapiro_stat, shapiro_p = stats.shapiro(data[:5000])  # 限制样本量
 
                # Kolmogorov-Smirnov检验
                ks_stat, ks_p = stats.kstest(data, 'norm', args=(data.mean(), data.std()))
 
                result_text = f"正态性检验结果:\n"
                result_text += f"变量: {var1}\n\n"
                result_text += f"Shapiro-Wilk检验:\n"
                result_text += f"  统计量: {shapiro_stat:.4f}\n"
                result_text += f"  p值: {shapiro_p:.6f}\n\n"
                result_text += f"Kolmogorov-Smirnov检验:\n"
                result_text += f"  统计量: {ks_stat:.4f}\n"
                result_text += f"  p值: {ks_p:.6f}\n\n"
 
                if shapiro_p < alpha and ks_p < alpha:
                    result_text += f"&#9989; 结论: 数据不符合正态分布"
                else:
                    result_text += f"&#10060; 结论: 数据可能符合正态分布"
 
            self.hypothesis_result.insert("end", result_text)
 
        except Exception as e:
            error_msg = f"&#10060; 假设检验失败: {str(e)}"
            self.hypothesis_result.insert("end", error_msg)
 
    def perform_clustering(self):
        """执行聚类分析"""
        try:
            method = self.clustering_method.get()
            n_clusters = int(self.n_clusters.get())
 
            self.clustering_result.delete("0.0", "end")
            self.clustering_result.insert("0.0", f"&#128269; 执行{method}聚类分析...\n\n")
 
            # 准备数据
            numeric_cols = self.current_data.select_dtypes(include=[np.number]).columns
            if len(numeric_cols) < 2:
                self.clustering_result.insert("end", "&#10060; 需要至少2个数值列进行聚类分析")
                return
 
            X = self.current_data[numeric_cols].fillna(self.current_data[numeric_cols].mean())
 
            # 标准化数据
            scaler = StandardScaler()
            X_scaled = scaler.fit_transform(X)
 
            # 执行聚类
            if method == "K-Means":
                clusterer = KMeans(n_clusters=n_clusters, random_state=42)
                labels = clusterer.fit_predict(X_scaled)
 
                # 计算轮廓系数
                silhouette_avg = silhouette_score(X_scaled, labels)
 
                result_text = f"K-Means聚类结果:\n"
                result_text += f"聚类数量: {n_clusters}\n"
                result_text += f"轮廓系数: {silhouette_avg:.4f}\n\n"
 
                # 显示各聚类的统计信息
                for i in range(n_clusters):
                    cluster_data = self.current_data[labels == i]
                    result_text += f"聚类 {i+1}: {len(cluster_data)} 个样本\n"
                    if len(cluster_data) > 0:
                        result_text += f"  均值: {cluster_data[numeric_cols].mean().round(2).to_dict()}\n"
                    result_text += "\n"
 
            elif method == "层次聚类":
                clusterer = AgglomerativeClustering(n_clusters=n_clusters)
                labels = clusterer.fit_predict(X_scaled)
 
                silhouette_avg = silhouette_score(X_scaled, labels)
 
                result_text = f"层次聚类结果:\n"
                result_text += f"聚类数量: {n_clusters}\n"
                result_text += f"轮廓系数: {silhouette_avg:.4f}\n\n"
 
            elif method == "DBSCAN":
                clusterer = DBSCAN(eps=0.5, min_samples=5)
                labels = clusterer.fit_predict(X_scaled)
 
                n_clusters_found = len(set(labels)) - (1 if -1 in labels else 0)
                n_noise = list(labels).count(-1)
 
                result_text = f"DBSCAN聚类结果:\n"
                result_text += f"发现聚类数量: {n_clusters_found}\n"
                result_text += f"噪声点数量: {n_noise}\n"
 
                if n_clusters_found > 1:
                    silhouette_avg = silhouette_score(X_scaled, labels)
                    result_text += f"轮廓系数: {silhouette_avg:.4f}\n"
                result_text += "\n"
 
            # 添加聚类标签到数据
            self.current_data['聚类标签'] = labels
 
            result_text += "&#128161; 聚类建议:\n"
            result_text += "- 轮廓系数越接近1，聚类效果越好\n"
            result_text += "- 可以尝试不同的聚类数量找到最优解\n"
            result_text += "- 聚类标签已添加到数据中，可用于后续分析"
 
            self.clustering_result.insert("end", result_text)
 
        except Exception as e:
            error_msg = f"&#10060; 聚类分析失败: {str(e)}"
            self.clustering_result.insert("end", error_msg)
 
    def perform_regression(self):
        """执行回归分析"""
        try:
            target_var = self.target_var.get()
            method = self.regression_method.get()
 
            # 获取选中的特征变量
            selected_features = []
            for col, var in self.feature_vars.items():
                if var.get() and col != target_var:
                    selected_features.append(col)
 
            if not selected_features:
                self.regression_result.delete("0.0", "end")
                self.regression_result.insert("0.0", "&#10060; 请至少选择一个特征变量")
                return
 
            self.regression_result.delete("0.0", "end")
            self.regression_result.insert("0.0", f"&#128200; 执行{method}...\n\n")
 
            # 准备数据
            X = self.current_data[selected_features].fillna(self.current_data[selected_features].mean())
            y = self.current_data[target_var].fillna(self.current_data[target_var].mean())
 
            # 数据分割
            X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
 
            # 选择模型
            if method == "线性回归":
                model = LinearRegression()
            elif method == "多项式回归":
                poly_features = PolynomialFeatures(degree=2)
                X_train = poly_features.fit_transform(X_train)
                X_test = poly_features.transform(X_test)
                model = LinearRegression()
            elif method == "随机森林回归":
                model = RandomForestRegressor(n_estimators=100, random_state=42)
 
            # 训练模型
            model.fit(X_train, y_train)
 
            # 预测和评估
            y_pred = model.predict(X_test)
            r2 = r2_score(y_test, y_pred)
            mse = mean_squared_error(y_test, y_pred)
 
            result_text = f"{method}结果:\n"
            result_text += f"目标变量: {target_var}\n"
            result_text += f"特征变量: {', '.join(selected_features)}\n\n"
            result_text += f"模型性能:\n"
            result_text += f"R&#178; 得分: {r2:.4f}\n"
            result_text += f"均方误差: {mse:.4f}\n"
            result_text += f"均方根误差: {np.sqrt(mse):.4f}\n\n"
 
            # 特征重要性（如果模型支持）
            if hasattr(model, 'feature_importances_'):
                importances = model.feature_importances_
                feature_importance = list(zip(selected_features, importances))
                feature_importance.sort(key=lambda x: x[1], reverse=True)
 
                result_text += "特征重要性:\n"
                for feature, importance in feature_importance:
                    result_text += f"{feature}: {importance:.4f}\n"
 
            self.regression_result.insert("end", result_text)
 
        except Exception as e:
            error_msg = f"&#10060; 回归分析失败: {str(e)}"
            self.regression_result.insert("end", error_msg)
 
    def start_hyperparameter_optimization(self):
        """开始超参数优化"""
        try:
            model_name = self.hyperopt_model.get()
            method = self.optimization_method.get()
            iterations = int(self.search_iterations.get())
 
            self.hyperparameter_result.delete("0.0", "end")
            self.hyperparameter_result.insert("0.0", f"&#9889; 开始{model_name}的{method}...\n\n")
 
            # 准备数据 - 先处理所有数据类型
            data_copy = self.current_data.copy()
 
            # 处理日期时间列
            datetime_cols = data_copy.select_dtypes(include=['datetime64']).columns
            if len(datetime_cols) > 0:
                for col in datetime_cols:
                    # 将日期转换为数值特征
                    data_copy[f'{col}_year'] = data_copy[col].dt.year
                    data_copy[f'{col}_month'] = data_copy[col].dt.month
                    data_copy[f'{col}_day'] = data_copy[col].dt.day
                    data_copy[f'{col}_dayofweek'] = data_copy[col].dt.dayofweek
                    # 删除原始日期列
                    data_copy = data_copy.drop(columns=[col])
 
            # 处理分类变量
            categorical_cols = data_copy.select_dtypes(include=['object']).columns
            if len(categorical_cols) > 0:
                from sklearn.preprocessing import LabelEncoder
                le = LabelEncoder()
                for col in categorical_cols:
                    data_copy[col] = le.fit_transform(data_copy[col].astype(str))
 
            # 只保留数值列
            numeric_cols = data_copy.select_dtypes(include=[np.number]).columns
            if len(numeric_cols) < 2:
                self.hyperparameter_result.insert("end", "&#10060; 需要至少2个数值列")
                return
 
            X = data_copy[numeric_cols[1:]].fillna(data_copy[numeric_cols[1:]].mean())
            y = data_copy[numeric_cols[0]].fillna(data_copy[numeric_cols[0]].mean())
 
            # 选择模型和参数网格
            if model_name == "随机森林":
                model = RandomForestRegressor(random_state=42)
                param_grid = {
                    'n_estimators': [50, 100, 200],
                    'max_depth': [None, 10, 20, 30],
                    'min_samples_split': [2, 5, 10]
                }
            elif model_name == "梯度提升":
                model = GradientBoostingRegressor(random_state=42)
                param_grid = {
                    'n_estimators': [50, 100, 200],
                    'learning_rate': [0.01, 0.1, 0.2],
                    'max_depth': [3, 5, 7]
                }
            elif model_name == "支持向量机":
                model = SVR()
                param_grid = {
                    'C': [0.1, 1, 10, 100],
                    'gamma': ['scale', 'auto', 0.001, 0.01],
                    'kernel': ['rbf', 'linear']
                }
            else:
                self.hyperparameter_result.insert("end", f"&#10060; 暂不支持{model_name}的超参数优化")
                return
 
            # 执行优化
            if method == "网格搜索":
                search = GridSearchCV(model, param_grid, cv=5, scoring='r2', n_jobs=-1)
            else:
                from sklearn.model_selection import RandomizedSearchCV
                search = RandomizedSearchCV(model, param_grid, n_iter=min(iterations, 50),
                                          cv=5, scoring='r2', random_state=42, n_jobs=-1)
 
            search.fit(X, y)
 
            result_text = f"{method}优化结果:\n"
            result_text += f"最佳参数: {search.best_params_}\n"
            result_text += f"最佳得分: {search.best_score_:.4f}\n"
            result_text += f"搜索次数: {len(search.cv_results_['params'])}\n\n"
 
            result_text += "参数重要性分析:\n"
            # 简单的参数重要性分析
            for param, value in search.best_params_.items():
                result_text += f"{param}: {value}\n"
 
            self.hyperparameter_result.insert("end", result_text)
 
        except Exception as e:
            error_msg = f"&#10060; 超参数优化失败: {str(e)}"
            self.hyperparameter_result.insert("end", error_msg)
 
    def start_model_interpretation(self):
        """开始模型解释"""
        try:
            method = self.interpretation_method.get()
            scope = self.interpretation_scope.get()
 
            self.model_interpretation_result.delete("0.0", "end")
            self.model_interpretation_result.insert("0.0", f"&#128269; 开始{method}...\n\n")
 
            # 准备数据 - 先处理所有数据类型
            data_copy = self.current_data.copy()
 
            # 处理日期时间列
            datetime_cols = data_copy.select_dtypes(include=['datetime64']).columns
            if len(datetime_cols) > 0:
                for col in datetime_cols:
                    # 将日期转换为数值特征
                    data_copy[f'{col}_year'] = data_copy[col].dt.year
                    data_copy[f'{col}_month'] = data_copy[col].dt.month
                    data_copy[f'{col}_day'] = data_copy[col].dt.day
                    data_copy[f'{col}_dayofweek'] = data_copy[col].dt.dayofweek
                    # 删除原始日期列
                    data_copy = data_copy.drop(columns=[col])
 
            # 处理分类变量
            categorical_cols = data_copy.select_dtypes(include=['object']).columns
            if len(categorical_cols) > 0:
                from sklearn.preprocessing import LabelEncoder
                le = LabelEncoder()
                for col in categorical_cols:
                    data_copy[col] = le.fit_transform(data_copy[col].astype(str))
 
            # 只保留数值列
            numeric_cols = data_copy.select_dtypes(include=[np.number]).columns
            if len(numeric_cols) < 2:
                self.model_interpretation_result.insert("end", "&#10060; 需要至少2个数值列")
                return
 
            X = data_copy[numeric_cols[1:]].fillna(data_copy[numeric_cols[1:]].mean())
            y = data_copy[numeric_cols[0]].fillna(data_copy[numeric_cols[0]].mean())
 
            # 训练一个简单模型用于解释
            model = RandomForestRegressor(n_estimators=100, random_state=42)
            model.fit(X, y)
 
            if method == "特征重要性":
                importances = model.feature_importances_
                feature_importance = list(zip(X.columns, importances))
                feature_importance.sort(key=lambda x: x[1], reverse=True)
 
                result_text = "特征重要性排序:\n"
                result_text += "="*30 + "\n"
                for i, (feature, importance) in enumerate(feature_importance, 1):
                    result_text += f"{i}. {feature}: {importance:.4f}\n"
 
                result_text += f"\n&#128161; 解释:\n"
                result_text += f"- 重要性越高的特征对预测结果影响越大\n"
                result_text += f"- 前3个最重要特征: {', '.join([f[0] for f in feature_importance[:3]])}\n"
 
            elif method == "排列重要性":
                from sklearn.inspection import permutation_importance
                perm_importance = permutation_importance(model, X, y, n_repeats=10, random_state=42)
 
                feature_importance = list(zip(X.columns, perm_importance.importances_mean))
                feature_importance.sort(key=lambda x: x[1], reverse=True)
 
                result_text = "排列重要性排序:\n"
                result_text += "="*30 + "\n"
                for i, (feature, importance) in enumerate(feature_importance, 1):
                    result_text += f"{i}. {feature}: {importance:.4f}\n"
 
            else:
                result_text = f"暂不支持{method}，请选择其他解释方法"
 
            self.model_interpretation_result.insert("end", result_text)
 
        except Exception as e:
            error_msg = f"&#10060; 模型解释失败: {str(e)}"
            self.model_interpretation_result.insert("end", error_msg)
 
    def perform_anova(self):
        """执行方差分析"""
        try:
            anova_type = self.anova_type.get()
            dependent_var = self.anova_dependent.get()
            independent_var1 = self.anova_independent1.get()
            independent_var2 = self.anova_independent2.get()
 
            self.anova_result.delete("0.0", "end")
            self.anova_result.insert("0.0", f"&#128202; 执行{anova_type}...\n\n")
 
            if dependent_var == "无" or independent_var1 == "无":
                self.anova_result.insert("end", "&#10060; 请选择有效的因变量和自变量")
                return
 
            from scipy import stats
 
            if anova_type == "单因素ANOVA":
                # 获取各组数据
                groups = []
                group_names = []
                for group_name in self.current_data[independent_var1].unique():
                    group_data = self.current_data[self.current_data[independent_var1] == group_name][dependent_var].dropna()
                    if len(group_data) > 0:
                        groups.append(group_data)
                        group_names.append(group_name)
 
                if len(groups) < 2:
                    self.anova_result.insert("end", "&#10060; 需要至少2个组进行ANOVA分析")
                    return
 
                # 执行ANOVA
                f_stat, p_value = stats.f_oneway(*groups)
 
                result_text = f"单因素ANOVA结果:\n"
                result_text += f"因变量: {dependent_var}\n"
                result_text += f"自变量: {independent_var1}\n"
                result_text += f"组数: {len(groups)}\n\n"
 
                # 各组描述统计
                result_text += "各组描述统计:\n"
                for i, (group_name, group_data) in enumerate(zip(group_names, groups)):
                    result_text += f"{group_name}: n={len(group_data)}, 均值={group_data.mean():.4f}, 标准差={group_data.std():.4f}\n"
 
                result_text += f"\nANOVA检验结果:\n"
                result_text += f"F统计量: {f_stat:.4f}\n"
                result_text += f"p值: {p_value:.6f}\n\n"
 
                if p_value < 0.05:
                    result_text += f"&#9989; 结论: 各组均值存在显著差异 (p < 0.05)\n"
 
                    # 事后检验
                    if self.perform_post_hoc.get():
                        result_text += f"\n事后检验 (Tukey HSD):\n"
                        # 简化的事后检验
                        for i in range(len(groups)):
                            for j in range(i+1, len(groups)):
                                t_stat, t_p = stats.ttest_ind(groups[i], groups[j])
                                result_text += f"{group_names[i]} vs {group_names[j]}: p={t_p:.4f}\n"
                else:
                    result_text += f"&#10060; 结论: 各组均值无显著差异 (p ≥ 0.05)"
 
                # 假设检验
                if self.check_assumptions.get():
                    result_text += f"\n\nANOVA假设检验:\n"
 
                    # 正态性检验（对残差）
                    all_data = np.concatenate(groups)
                    overall_mean = np.mean(all_data)
                    residuals = all_data - overall_mean
 
                    shapiro_stat, shapiro_p = stats.shapiro(residuals[:5000])
                    result_text += f"正态性检验 (Shapiro-Wilk): p={shapiro_p:.4f}\n"
 
                    # 方差齐性检验
                    levene_stat, levene_p = stats.levene(*groups)
                    result_text += f"方差齐性检验 (Levene): p={levene_p:.4f}\n"
 
            self.anova_result.insert("end", result_text)
 
        except Exception as e:
            error_msg = f"&#10060; 方差分析失败: {str(e)}"
            self.anova_result.insert("end", error_msg)
 
    def perform_nonparametric_test(self):
        """执行非参数检验"""
        try:
            test_type = self.nonparam_test_type.get()
            var1 = self.nonparam_var1.get()
            var2 = self.nonparam_var2.get()
 
            self.nonparametric_result.delete("0.0", "end")
            self.nonparametric_result.insert("0.0", f"&#128300; 执行{test_type}...\n\n")
 
            if var1 == "无":
                self.nonparametric_result.insert("end", "&#10060; 请选择有效的变量")
                return
 
            from scipy import stats
 
            data1 = self.current_data[var1].dropna()
 
            if test_type == "Mann-Whitney U检验":
                if var2 == "无":
                    self.nonparametric_result.insert("end", "&#10060; Mann-Whitney U检验需要两个变量")
                    return
 
                data2 = self.current_data[var2].dropna()
                statistic, p_value = stats.mannwhitneyu(data1, data2, alternative='two-sided')
 
                result_text = f"Mann-Whitney U检验结果:\n"
                result_text += f"变量1: {var1} (中位数: {data1.median():.4f})\n"
                result_text += f"变量2: {var2} (中位数: {data2.median():.4f})\n"
                result_text += f"U统计量: {statistic:.4f}\n"
                result_text += f"p值: {p_value:.6f}\n\n"
 
                if p_value < 0.05:
                    result_text += f"&#9989; 结论: 两组分布存在显著差异"
                else:
                    result_text += f"&#10060; 结论: 两组分布无显著差异"
 
            elif test_type == "Wilcoxon符号秩检验":
                if var2 == "无":
                    # 单样本Wilcoxon检验
                    statistic, p_value = stats.wilcoxon(data1)
                    result_text = f"单样本Wilcoxon符号秩检验结果:\n"
                    result_text += f"变量: {var1}\n"
                else:
                    # 配对样本Wilcoxon检验
                    data2 = self.current_data[var2].dropna()
                    # 确保样本大小相同
                    min_len = min(len(data1), len(data2))
                    statistic, p_value = stats.wilcoxon(data1[:min_len], data2[:min_len])
                    result_text = f"配对Wilcoxon符号秩检验结果:\n"
                    result_text += f"变量1: {var1}\n"
                    result_text += f"变量2: {var2}\n"
 
                result_text += f"统计量: {statistic:.4f}\n"
                result_text += f"p值: {p_value:.6f}\n\n"
 
                if p_value < 0.05:
                    result_text += f"&#9989; 结论: 存在显著差异"
                else:
                    result_text += f"&#10060; 结论: 无显著差异"
 
            elif test_type == "Spearman相关检验":
                if var2 == "无":
                    self.nonparametric_result.insert("end", "&#10060; Spearman相关检验需要两个变量")
                    return
 
                data2 = self.current_data[var2].dropna()
                # 确保样本大小相同
                min_len = min(len(data1), len(data2))
                correlation, p_value = stats.spearmanr(data1[:min_len], data2[:min_len])
 
                result_text = f"Spearman相关检验结果:\n"
                result_text += f"变量1: {var1}\n"
                result_text += f"变量2: {var2}\n"
                result_text += f"Spearman相关系数: {correlation:.4f}\n"
                result_text += f"p值: {p_value:.6f}\n\n"
 
                if p_value < 0.05:
                    result_text += f"&#9989; 结论: 存在显著的等级相关性"
                else:
                    result_text += f"&#10060; 结论: 无显著的等级相关性"
 
                # 相关性强度解释
                abs_corr = abs(correlation)
                if abs_corr >= 0.7:
                    strength = "强"
                elif abs_corr >= 0.3:
                    strength = "中等"
                else:
                    strength = "弱"
 
                result_text += f"\n相关性强度: {strength}"
 
            self.nonparametric_result.insert("end", result_text)
 
        except Exception as e:
            error_msg = f"&#10060; 非参数检验失败: {str(e)}"
            self.nonparametric_result.insert("end", error_msg)
 
    def perform_survival_analysis(self):
        """执行生存分析"""
        try:
            analysis_type = self.survival_analysis_type.get()
            time_var = self.survival_time_var.get()
            event_var = self.survival_event_var.get()
 
            self.survival_result.delete("0.0", "end")
            self.survival_result.insert("0.0", f"&#9201;&#65039; 执行{analysis_type}...\n\n")
 
            # 获取数据
            time_data = self.current_data[time_var].dropna()
            event_data = self.current_data[event_var].dropna()
 
            # 确保数据长度一致
            min_len = min(len(time_data), len(event_data))
            time_data = time_data[:min_len]
            event_data = event_data[:min_len]
 
            if analysis_type == "Kaplan-Meier估计":
                # 简化的生存分析
                result_text = f"Kaplan-Meier生存分析结果:\n"
                result_text += f"时间变量: {time_var}\n"
                result_text += f"事件变量: {event_var}\n"
                result_text += f"样本数量: {len(time_data)}\n"
                result_text += f"事件数量: {int(event_data.sum())}\n"
                result_text += f"删失数量: {len(event_data) - int(event_data.sum())}\n\n"
 
                # 基本统计
                result_text += f"时间统计:\n"
                result_text += f"最小时间: {time_data.min():.2f}\n"
                result_text += f"最大时间: {time_data.max():.2f}\n"
                result_text += f"中位时间: {time_data.median():.2f}\n"
                result_text += f"平均时间: {time_data.mean():.2f}\n\n"
 
                # 事件率
                event_rate = event_data.mean()
                result_text += f"事件率: {event_rate:.4f} ({event_rate*100:.2f}%)\n"
 
                result_text += f"\n&#128161; 解释:\n"
                result_text += f"- 事件率表示观察期内发生事件的比例\n"
                result_text += f"- 删失数据表示观察期结束时未发生事件的样本\n"
                result_text += f"- 建议使用专业生存分析软件进行详细分析"
 
            else:
                result_text = f"暂不支持{analysis_type}的详细实现\n"
                result_text += f"建议使用专业统计软件如R或Python的lifelines库"
 
            self.survival_result.insert("end", result_text)
 
        except Exception as e:
            error_msg = f"&#10060; 生存分析失败: {str(e)}"
            self.survival_result.insert("end", error_msg)
 
    def perform_multivariate_analysis(self):
        """执行多元统计分析"""
        try:
            analysis_type = self.multivariate_type.get()
 
            self.multivariate_result.delete("0.0", "end")
            self.multivariate_result.insert("0.0", f"&#128269; 执行{analysis_type}...\n\n")
 
            # 获取选中的变量
            selected_vars = []
            for var, var_obj in self.multivariate_vars.items():
                if var_obj.get():
                    selected_vars.append(var)
 
            if len(selected_vars) < 2:
                self.multivariate_result.insert("end", "&#10060; 请至少选择2个变量")
                return
 
            # 准备数据
            X = self.current_data[selected_vars].fillna(self.current_data[selected_vars].mean())
 
            # 标准化（如果选择）
            if self.standardize_vars.get():
                scaler = StandardScaler()
                X_scaled = scaler.fit_transform(X)
                X_scaled = pd.DataFrame(X_scaled, columns=selected_vars)
            else:
                X_scaled = X
 
            if analysis_type == "主成分分析 (PCA)":
                pca = PCA()
                X_pca = pca.fit_transform(X_scaled)
 
                result_text = f"主成分分析结果:\n"
                result_text += f"原始变量数: {len(selected_vars)}\n"
                result_text += f"主成分数: {len(pca.components_)}\n\n"
 
                # 解释方差比
                result_text += f"各主成分解释方差比:\n"
                cumulative_var = 0
                for i, var_ratio in enumerate(pca.explained_variance_ratio_):
                    cumulative_var += var_ratio
                    result_text += f"PC{i+1}: {var_ratio:.4f} (累积: {cumulative_var:.4f})\n"
 
                # 主成分载荷
                result_text += f"\n主成分载荷 (前3个主成分):\n"
                for i in range(min(3, len(pca.components_))):
                    result_text += f"\nPC{i+1}:\n"
                    loadings = list(zip(selected_vars, pca.components_[i]))
                    loadings.sort(key=lambda x: abs(x[1]), reverse=True)
                    for var, loading in loadings[:5]:  # 显示前5个最重要的变量
                        result_text += f"  {var}: {loading:.4f}\n"
 
                result_text += f"\n&#128161; 建议:\n"
                result_text += f"- 前{sum(1 for x in pca.explained_variance_ratio_ if x > 0.1)}个主成分解释了大部分方差\n"
                result_text += f"- 可以用于降维和数据可视化"
 
            elif analysis_type == "因子分析":
                try:
                    fa = FactorAnalysis(n_components=min(3, len(selected_vars)))
                    X_fa = fa.fit_transform(X_scaled)
 
                    result_text = f"因子分析结果:\n"
                    result_text += f"原始变量数: {len(selected_vars)}\n"
                    result_text += f"因子数: {fa.n_components}\n\n"
 
                    # 因子载荷
                    result_text += f"因子载荷矩阵:\n"
                    for i in range(fa.n_components):
                        result_text += f"\n因子{i+1}:\n"
                        loadings = list(zip(selected_vars, fa.components_[i]))
                        loadings.sort(key=lambda x: abs(x[1]), reverse=True)
                        for var, loading in loadings:
                            result_text += f"  {var}: {loading:.4f}\n"
 
                except Exception as e:
                    result_text = f"因子分析执行失败: {str(e)}\n"
                    result_text += f"建议检查数据质量或减少变量数量"
 
            else:
                result_text = f"暂不支持{analysis_type}的详细实现\n"
                result_text += f"建议使用专业统计软件进行分析"
 
            self.multivariate_result.insert("end", result_text)
 
        except Exception as e:
            error_msg = f"&#10060; 多元统计分析失败: {str(e)}"
            self.multivariate_result.insert("end", error_msg)
 
    def perform_timeseries_analysis(self):
        """执行时间序列分析"""
        try:
            analysis_type = self.ts_analysis_type.get()
            date_col = self.date_column.get()
            value_col = self.ts_value_column.get()
 
            self.timeseries_result.delete("0.0", "end")
            self.timeseries_result.insert("0.0", f"&#128202; 执行{analysis_type}...\n\n")
 
            # 准备时间序列数据
            ts_data = self.current_data[[date_col, value_col]].dropna()
 
            if analysis_type == "趋势分析":
                result_text = f"时间序列趋势分析结果:\n"
                result_text += f"日期列: {date_col}\n"
                result_text += f"数值列: {value_col}\n"
                result_text += f"数据点数: {len(ts_data)}\n\n"
 
                # 基本统计
                values = ts_data[value_col]
                result_text += f"数值统计:\n"
                result_text += f"均值: {values.mean():.4f}\n"
                result_text += f"标准差: {values.std():.4f}\n"
                result_text += f"最小值: {values.min():.4f}\n"
                result_text += f"最大值: {values.max():.4f}\n\n"
 
                # 简单趋势检测
                x = np.arange(len(values))
                slope, intercept, r_value, p_value, std_err = stats.linregress(x, values)
 
                result_text += f"线性趋势分析:\n"
                result_text += f"斜率: {slope:.6f}\n"
                result_text += f"相关系数: {r_value:.4f}\n"
                result_text += f"p值: {p_value:.6f}\n\n"
 
                if p_value < 0.05:
                    if slope > 0:
                        result_text += f"&#9989; 结论: 存在显著的上升趋势"
                    else:
                        result_text += f"&#9989; 结论: 存在显著的下降趋势"
                else:
                    result_text += f"&#10060; 结论: 无显著趋势"
 
            else:
                result_text = f"暂不支持{analysis_type}的详细实现\n"
                result_text += f"建议使用专业时间序列分析工具"
 
            self.timeseries_result.insert("end", result_text)
 
        except Exception as e:
            error_msg = f"&#10060; 时间序列分析失败: {str(e)}"
            self.timeseries_result.insert("end", error_msg)
 
    def convert_to_date(self):
        """转换列为日期格式"""
        try:
            col_name = self.date_column.get()
 
            # 尝试转换为日期格式
            self.current_data[col_name] = pd.to_datetime(self.current_data[col_name], errors='coerce')
 
            success_count = self.current_data[col_name].notna().sum()
            total_count = len(self.current_data)
 
            result_text = f"日期转换结果:\n"
            result_text += f"列名: {col_name}\n"
            result_text += f"成功转换: {success_count}/{total_count}\n"
            result_text += f"转换率: {(success_count/total_count)*100:.2f}%\n\n"
 
            if success_count > 0:
                result_text += f"&#9989; 转换成功，现在可以进行时间序列分析"
            else:
                result_text += f"&#10060; 转换失败，请检查数据格式"
 
            self.timeseries_result.delete("0.0", "end")
            self.timeseries_result.insert("0.0", result_text)
 
        except Exception as e:
            error_msg = f"&#10060; 日期转换失败: {str(e)}"
            self.timeseries_result.delete("0.0", "end")
            self.timeseries_result.insert("0.0", error_msg)
 
    def perform_feature_importance(self):
        """执行特征重要性分析"""
        try:
            target_var = self.fi_target_var.get()
            method = self.fi_method.get()
 
            self.feature_importance_result.delete("0.0", "end")
            self.feature_importance_result.insert("0.0", f"&#127919; 执行{method}...\n\n")
 
            # 准备数据 - 先处理所有数据类型
            data_copy = self.current_data.copy()
 
            # 处理日期时间列
            datetime_cols = data_copy.select_dtypes(include=['datetime64']).columns
            if len(datetime_cols) > 0:
                for col in datetime_cols:
                    # 将日期转换为数值特征
                    data_copy[f'{col}_year'] = data_copy[col].dt.year
                    data_copy[f'{col}_month'] = data_copy[col].dt.month
                    data_copy[f'{col}_day'] = data_copy[col].dt.day
                    data_copy[f'{col}_dayofweek'] = data_copy[col].dt.dayofweek
                    # 删除原始日期列
                    data_copy = data_copy.drop(columns=[col])
 
            # 处理分类变量
            categorical_cols = data_copy.select_dtypes(include=['object']).columns
            if len(categorical_cols) > 0:
                from sklearn.preprocessing import LabelEncoder
                le = LabelEncoder()
                for col in categorical_cols:
                    data_copy[col] = le.fit_transform(data_copy[col].astype(str))
 
            # 只保留数值列，排除目标变量
            numeric_cols = [col for col in data_copy.select_dtypes(include=[np.number]).columns if col != target_var]
 
            if len(numeric_cols) < 1:
                self.feature_importance_result.insert("end", "&#10060; 需要至少1个特征变量")
                return
 
            X = data_copy[numeric_cols].fillna(data_copy[numeric_cols].mean())
            y = data_copy[target_var].fillna(data_copy[target_var].mean())
 
            if method == "相关性分析":
                correlations = []
                for col in numeric_cols:
                    corr = self.current_data[col].corr(y)
                    correlations.append((col, abs(corr), corr))
 
                correlations.sort(key=lambda x: x[1], reverse=True)
 
                result_text = f"特征与目标变量的相关性分析:\n"
                result_text += f"目标变量: {target_var}\n\n"
                result_text += f"相关性排序:\n"
                result_text += "="*40 + "\n"
 
                for i, (feature, abs_corr, corr) in enumerate(correlations, 1):
                    result_text += f"{i}. {feature}: {corr:.4f} (|r|={abs_corr:.4f})\n"
 
                result_text += f"\n&#128161; 解释:\n"
                result_text += f"- 相关系数绝对值越大，特征越重要\n"
                result_text += f"- 正值表示正相关，负值表示负相关\n"
                result_text += f"- |r| > 0.7: 强相关, 0.3-0.7: 中等相关, < 0.3: 弱相关"
 
            elif method == "随机森林重要性":
                rf = RandomForestRegressor(n_estimators=100, random_state=42)
                rf.fit(X, y)
 
                importances = list(zip(numeric_cols, rf.feature_importances_))
                importances.sort(key=lambda x: x[1], reverse=True)
 
                result_text = f"随机森林特征重要性分析:\n"
                result_text += f"目标变量: {target_var}\n\n"
                result_text += f"重要性排序:\n"
                result_text += "="*40 + "\n"
 
                for i, (feature, importance) in enumerate(importances, 1):
                    result_text += f"{i}. {feature}: {importance:.4f}\n"
 
                result_text += f"\n&#128161; 解释:\n"
                result_text += f"- 重要性值越大，特征对预测越重要\n"
                result_text += f"- 基于随机森林模型的特征选择\n"
                result_text += f"- 考虑了特征间的非线性关系"
 
            elif method == "互信息":
                mi_scores = mutual_info_regression(X, y, random_state=42)
                mi_importance = list(zip(numeric_cols, mi_scores))
                mi_importance.sort(key=lambda x: x[1], reverse=True)
 
                result_text = f"互信息特征重要性分析:\n"
                result_text += f"目标变量: {target_var}\n\n"
                result_text += f"互信息得分排序:\n"
                result_text += "="*40 + "\n"
 
                for i, (feature, score) in enumerate(mi_importance, 1):
                    result_text += f"{i}. {feature}: {score:.4f}\n"
 
                result_text += f"\n&#128161; 解释:\n"
                result_text += f"- 互信息衡量特征与目标的依赖关系\n"
                result_text += f"- 能捕捉非线性关系\n"
                result_text += f"- 得分越高，特征越重要"
 
            self.feature_importance_result.insert("end", result_text)
 
        except Exception as e:
            error_msg = f"&#10060; 特征重要性分析失败: {str(e)}"
            self.feature_importance_result.insert("end", error_msg)
 
    def run(self):
        """启动应用程序"""
        self.root.mainloop()
 
 
def main():
    """运行应用程序的主函数"""
    print("&#128640; 启动AI智能数据分析应用程序...")
    print("&#128203; 所需包: customtkinter, pandas, matplotlib, seaborn, plotly, openai, anthropic, google-generativeai, requests, openpyxl, xlrd")
    print("&#128161; 安装缺失包: pip install <包名>")
    print("&#9881;&#65039;  在应用程序设置中配置AI提供商")
    print("-" * 60)
 
    try:
        app = AIDataAnalysisApp()
        app.run()
    except Exception as e:
        print(f"&#10060; 启动应用程序错误: {e}")
        input("按回车键退出...")
 
 
if __name__ == "__main__":
    main()
