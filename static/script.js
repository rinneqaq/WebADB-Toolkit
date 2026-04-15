document.addEventListener('DOMContentLoaded', () => {
    const pages = {
        device: `
            <div class="card">
                <div class="card-title">📱 已连接设备</div>
                <div id="device-list" class="device-list">正在获取...</div>
            </div>
            <div class="card">
                <div class="card-title">⚡ 快速操作 & 投屏</div>
                <div class="btn-group" style="display: flex; gap: 10px; margin-bottom: 20px;">
                    <button onclick="deviceAction('reboot')" class="btn btn-primary">重启</button>
                    <button onclick="deviceAction('reboot', 'recovery')" class="btn" style="background:var(--card-bg); color:var(--text-main); border: 1px solid var(--glass-border);">重启至 Recovery</button>
                    <button onclick="deviceAction('reboot', 'bootloader')" class="btn" style="background:var(--card-bg); color:var(--text-main); border: 1px solid var(--glass-border);">重启至 Fastboot</button>
                </div>
                <div class="input-group" style="display: flex; gap: 10px; margin-bottom: 20px;">
                    <input type="text" id="text-input" placeholder="输入要发送到手机的文本..." style="flex:1; padding: 10px; border-radius: 8px; border: 1px solid var(--glass-border); background: rgba(0,0,0,0.2); color: #fff;">
                    <button onclick="sendText()" class="btn btn-primary">📤 发送文本</button>
                </div>
                <div class="input-group" style="display: flex; gap: 10px; margin-bottom: 20px;">
                    <button onclick="pickPath('dir', 'media-save-dir')" class="btn" style="background:var(--card-bg); color:var(--text-main);">📂 保存目录</button>
                    <input type="text" id="media-save-dir" placeholder="请选择截图或录像保存目录 (留空则默认本程序目录)" style="flex:1; padding: 10px; border-radius: 8px; border: 1px solid var(--glass-border); background: rgba(0,0,0,0.2); color: #fff;">
                </div>
                <div class="btn-group" style="display: flex; gap: 10px;">
                    <button onclick="executeAction('screenshot')" class="btn btn-primary" style="background: #10b981;">📸 截取屏幕</button>
                    <button onclick="manageScreenrecord('start')" id="btn-record-start" class="btn btn-primary" style="background: #e11d48;">⏺ 开始视频录制</button>
                    <button onclick="manageScreenrecord('stop')" id="btn-record-stop" class="btn btn-primary" style="background: var(--card-bg); color: var(--text-main); display: none;">⏹ 停止并保存</button>
                    <button onclick="startScrcpy()" class="btn btn-primary" style="background: #f59e0b;">🎬 启动高清投屏</button>
                </div>
            </div>
            <div class="card">
                <div class="card-title">⌨️ ADB 原始终端</div>
                <div class="input-group" style="display:flex; gap:10px;">
                    <span style="padding:10px; color: var(--success); font-family: 'JetBrains Mono', monospace; font-weight: bold;">$ adb</span>
                    <input type="text" id="raw-cmd-input" placeholder="输入原始命令，例如: shell pm list packages -3" style="flex:1; padding:10px; border-radius:8px; border: 1px solid var(--glass-border); background: rgba(0,0,0,0.2); color: #fff; font-family: 'JetBrains Mono', monospace;">
                    <button onclick="executeRawCmd()" class="btn btn-primary" style="background:#8b5cf6;">执行命令</button>
                </div>
                <pre id="raw-cmd-output" style="margin-top:20px; background: #020617; color: #a5b4fc; padding:15px; border-radius:8px; max-height:200px; overflow-y:auto; font-family: 'JetBrains Mono', monospace; font-size:13px;"></pre>
            </div>
        `,
        file: `
            <div class="card" style="display:flex; flex-direction:column; height: 75vh;">
                <div class="card-title">📁 双向文件传输</div>
                <div style="display:flex; gap: 20px; flex:1; overflow: hidden;">
                    <!-- Remote -->
                    <div style="flex:1; display:flex; flex-direction:column; border:1px solid var(--glass-border); border-radius:12px; padding: 15px; background: rgba(0,0,0,0.1);">
                        <h3 style="margin-bottom:10px; color: var(--text-sub);">📱 Remote (手机)</h3>
                        <div style="display:flex; gap: 10px; margin-bottom: 10px;">
                            <button onclick="loadFiles(document.getElementById('remote-path').value.replace(/[^/]+\/?$/, ''))" class="btn" style="background:var(--card-bg); color:var(--text-main); padding: 5px 10px;">⬆ 返回</button>
                            <input type="text" id="remote-path" value="/sdcard/" onchange="loadFiles(this.value)" style="flex:1; padding: 5px; border-radius: 5px; border: 1px solid var(--glass-border); background: transparent; color: #fff;">
                            <button onclick="loadFiles(document.getElementById('remote-path').value)" class="btn" style="background:var(--card-bg); color:var(--text-main); padding: 5px 10px;">🔄</button>
                        </div>
                        <div id="file-list" class="file-table" style="flex:1; overflow-y:auto;">正在加载...</div>
                    </div>
                    <!-- Central Actions -->
                    <div style="display:flex; flex-direction:column; justify-content: center; gap: 20px;">
                        <button onclick="transferFiles('pull')" class="btn btn-primary" style="background:#10b981;">提取至电脑 ➔</button>
                        <button onclick="transferFiles('push')" class="btn btn-primary">⬅ 推送至手机</button>
                        <button onclick="deleteFiles('remote')" class="btn btn-primary" style="background:var(--danger);">🗑 删除手机端</button>
                        <button onclick="deleteFiles('local')" class="btn btn-primary" style="background:var(--danger);">🗑 删除电脑端</button>
                    </div>
                    <!-- Local -->
                    <div style="flex:1; display:flex; flex-direction:column; border:1px solid var(--glass-border); border-radius:12px; padding: 15px; background: rgba(0,0,0,0.1);">
                        <h3 style="margin-bottom:10px; color: var(--text-sub);">💻 Local (电脑)</h3>
                        <div style="display:flex; gap: 10px; margin-bottom: 10px;">
                            <button onclick="loadLocalFiles(document.getElementById('local-path').value.replace(/[^/]+[\\\\/]?$/, ''))" class="btn" style="background:var(--card-bg); color:var(--text-main); padding: 5px 10px;">⬆ 返回</button>
                            <input type="text" id="local-path" value="C:/" onchange="loadLocalFiles(this.value)" style="flex:1; padding: 5px; border-radius: 5px; border: 1px solid var(--glass-border); background: transparent; color: #fff;">
                            <button onclick="loadLocalFiles(document.getElementById('local-path').value)" class="btn" style="background:var(--card-bg); color:var(--text-main); padding: 5px 10px;">🔄</button>
                        </div>
                        <div id="local-file-list" class="file-table" style="flex:1; overflow-y:auto;">正在加载...</div>
                    </div>
                </div>
            </div>
        `,
        app: `
            <div style="display:flex; gap:20px;">
                <div class="card" style="flex:1;">
                    <div class="card-title">📥 安装应用 (单个 / 批量)</div>
                    <div class="input-group" style="display:flex; gap:10px; margin-bottom:15px;">
                        <button onclick="pickPath('file', 'apk-path')" class="btn" style="background:var(--card-bg); color:var(--text-main);">📂</button>
                        <input type="text" id="apk-path" placeholder="输入单个 APK 的绝对路径..." style="flex:1; padding:10px; border-radius:8px; border: 1px solid var(--glass-border); background: rgba(0,0,0,0.2); color: #fff;">
                        <button onclick="installApp()" class="btn btn-primary">单个安装</button>
                    </div>
                    <div class="input-group" style="display:flex; gap:10px; margin-bottom:20px;">
                        <button onclick="pickPaths('files', 'batch-apk-paths')" class="btn" style="background:var(--card-bg); color:var(--text-main);">📂 多选文件</button>
                        <input type="text" id="batch-apk-paths" placeholder="点击左侧选择多个 APK 文件..." style="flex:1; padding:10px; border-radius:8px; border: 1px solid var(--glass-border); background: rgba(0,0,0,0.2); color: #fff;" readonly>
                        <button onclick="batchInstallApps()" class="btn btn-primary" style="background:#f59e0b;">批量安装全部</button>
                    </div>
                    <div class="card-title" style="margin-top:30px;">🚀 启动与卸载 (单一包名)</div>
                     <div class="input-group" style="display:flex; gap:10px; margin-bottom:15px;">
                        <input type="text" id="pkg-input" placeholder="输入包名..." style="flex:1; padding:10px; border-radius:8px; border: 1px solid var(--glass-border); background: rgba(0,0,0,0.2); color: #fff;">
                        <button onclick="pasteToPkgInput()" class="btn" style="background: var(--card-bg); color: var(--text-main); font-size: 12px; padding: 5px 10px;">📋 粘贴</button>
                        <button onclick="appAction('launch')" class="btn btn-primary" style="background:#10b981;">启动</button>
                        <button onclick="appAction('uninstall')" class="btn btn-primary" style="background:var(--danger);">卸载</button>
                    </div>
                    <div class="card-title" style="margin-top:20px;">🗑 手动批量卸载</div>
                    <div style="margin-bottom: 10px; display:flex; gap: 10px; align-items: flex-end;">
                        <textarea id="manual-uninstall-list" placeholder="在此粘贴多行包名 (每行一个)...&#10;com.example.app1&#10;com.example.app2" style="flex:1; height: 100px; padding: 10px; border-radius: 8px; border: 1px solid var(--glass-border); background: rgba(0,0,0,0.2); color: #fff; font-family: monospace;"></textarea>
                        <div style="display: flex; flex-direction: column; gap: 10px;">
                            <button onclick="pasteClipboardToUninstall()" class="btn" style="background:var(--card-bg); color:var(--text-main); font-size:12px;">📋 一键覆盖粘贴</button>
                            <button onclick="manualBatchUninstall()" class="btn btn-primary" style="background:#e11d48;">卸载</button>
                        </div>
                    </div>
                </div>
                <div class="card" style="flex:1; display:flex; flex-direction:column;">
                    <div class="card-title" style="display:flex; justify-content:space-between;">
                        <span>📋 第三方应用列表</span>
                        <div>
                            <button onclick="selectAllApps()" class="btn" style="background:var(--card-bg); color:var(--text-main); font-size:12px; padding:5px 10px;">☑ 全选</button>
                            <button onclick="loadApps()" class="btn" style="background:var(--card-bg); color:var(--text-main); font-size:12px; padding:5px 10px;">🔄 刷新</button>
                        </div>
                    </div>
                    <div style="margin-bottom: 10px; display:flex; gap: 10px;">
                        <button onclick="batchAppAction('clear')" class="btn" style="background:#f59e0b; color:#fff; font-size:12px;">🧹 批量清除数据</button>
                        <button onclick="batchAppAction('uninstall')" class="btn" style="background:var(--danger); color:#fff; font-size:12px;">🗑 批量卸载</button>
                    </div>
                    <div id="app-list-container" style="flex:1; background: rgba(0,0,0,0.2); border: 1px solid var(--glass-border); border-radius: 8px; padding: 10px; font-family: 'Consolas', monospace; overflow-y: auto; display: flex; flex-direction: column; gap: 5px;">
                        <span style="color:var(--text-sub)">正在加载...</span>
                    </div>
                </div>
            </div>
        `,
        excel: `
            <div class="card">
                <div class="card-title">📊 Excel 智能同步</div>
                <p style="color: var(--text-sub); margin-bottom: 20px;">选择一个目标 Excel 文件进行自动填充和关联。</p>
                <div class="input-group" style="display:flex; gap:10px;">
                    <button onclick="pickPath('file', 'excel-path')" class="btn" style="background:var(--card-bg); color:var(--text-main);">📂 浏览</button>
                    <input type="text" id="excel-path" placeholder="Excel 文件绝对路径..." style="flex:1; padding:10px; border-radius:8px; border: 1px solid var(--glass-border); background: rgba(0,0,0,0.2); color: #fff;">
                    <button onclick="syncExcel()" class="btn btn-primary">开始同步</button>
                </div>
                <div id="excel-logs" class="log-view" style="margin-top:20px; height: 300px; overflow-y: auto; background: #000; padding:10px; font-family: monospace;"></div>
            </div>
        `,
        log: `
            <div class="card">
                <div class="card-title">📋 Logcat 实时日志</div>
                <div class="log-actions">
                    <button onclick="startLogcat()" class="btn btn-primary">开始抓取</button>
                    <button onclick="stopLogcat()" class="btn btn-primary" style="background: var(--danger)">停止</button>
                </div>
                <div id="log-output" class="log-view" style="margin-top: 20px; height: 500px; overflow-y: auto; background: #020617; color: #10b981; padding: 15px; font-family: 'JetBrains Mono', monospace; font-size: 13px;"></div>
            </div>
        `,
        history: `
            <div class="card" style="height: 80vh; display: flex; flex-direction: column;">
                <div class="card-title" style="display: flex; justify-content: space-between; align-items: center;">
                    <span style="display:flex; align-items:center; gap:10px;">📜 操作历史与审计 <span style="font-size:12px; color:var(--text-sub); border:1px solid var(--glass-border); padding:3px 8px; border-radius:5px;">Connected to TDSQL Cloud</span></span>
                    <div style="display:flex; gap:10px; align-items:center;">
                        <div class="glass-segmented" style="display:flex; background: rgba(0,0,0,0.3); border-radius: 8px; padding: 4px; border: 1px solid var(--glass-border); gap: 4px;">
                            <button id="hf-all" onclick="setHistoryFilter('all')" class="btn" style="padding: 5px 12px; border-radius: 6px; border: none; background: #3b82f6; color: #fff; font-size: 12px; font-weight: 600; transition: 0.2s;">🌏 全部</button>
                            <button id="hf-install" onclick="setHistoryFilter('install')" class="btn" style="padding: 5px 12px; border-radius: 6px; border: none; background: transparent; color: var(--text-sub); font-size: 12px; font-weight: 500; transition: 0.2s;">📦 安装</button>
                            <button id="hf-uninstall" onclick="setHistoryFilter('uninstall')" class="btn" style="padding: 5px 12px; border-radius: 6px; border: none; background: transparent; color: var(--text-sub); font-size: 12px; font-weight: 500; transition: 0.2s;">🗑️ 卸载</button>
                            <button id="hf-clear" onclick="setHistoryFilter('clear')" class="btn" style="padding: 5px 12px; border-radius: 6px; border: none; background: transparent; color: var(--text-sub); font-size: 12px; font-weight: 500; transition: 0.2s;">🧹 清理</button>
                        </div>
                        <button onclick="loadHistory(currentHistoryPage)" class="btn" style="background:var(--card-bg); color:var(--text-main); font-size:12px; padding:6px 12px;">🔄 刷新</button>
                    </div>
                </div>
                
                <div id="history-wrapper" style="flex:1; display:flex; flex-direction:column; margin-top: 20px; overflow:hidden;">
                    <div id="history-list" style="flex:1; overflow-y:auto; padding-right:10px;">
                        正在加载云端数据库历史记录...
                    </div>
                    <div id="history-pagination" style="display:flex; justify-content:space-between; align-items:center; margin-top:15px; padding-top:10px; border-top:1px solid rgba(255,255,255,0.05); min-height: 40px;">
                    </div>
                </div>
            </div>
            
            <div id="history-details-modal" style="position: fixed; inset: 0; background: rgba(0,0,0,0.6); backdrop-filter: blur(8px); display: none; align-items: center; justify-content: center; z-index: 10000; opacity: 1;">
                <div class="progress-card" style="width: 600px; max-height: 80vh; display: flex; flex-direction: column; text-align: left; position: relative;">
                    <div style="position: absolute; top: 18px; right: 20px; cursor: pointer; color: var(--text-sub); font-size: 20px;" onclick="closeHistoryDetails()">✕</div>
                    <h2 id="history-details-title" style="margin-bottom: 20px; font-size: 20px; color: var(--text-main);">📋 操作明细</h2>
                    <div style="flex: 1; overflow-y: auto;">
                        <h3 style="color: var(--success); font-size: 14px; margin-bottom: 10px;">选择的目标应用 / 文件：</h3>
                        <div id="history-success-list" style="background: rgba(0,0,0,0.2); padding: 10px; border-radius: 8px; border: 1px solid var(--glass-border); color: #a5b4fc; font-family: 'JetBrains Mono', monospace; font-size: 13px; max-height: 200px; overflow-y: auto; margin-bottom: 20px; word-break: break-all;">无</div>
                        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom: 10px;">
                            <h3 style="color: var(--danger); font-size: 14px; margin:0;">发生失败的应用明细：</h3>
                            <button id="history-retry-btn" onclick="retryFailedApps()" class="btn" style="display:none; background: #3b82f6; color: #fff; font-size:12px; padding: 4px 10px; box-shadow: 0 0 10px rgba(59,130,246,0.3);">🚀 重装选中的项 (-0- 记录不存表)</button>
                        </div>
                        <div id="history-fail-list" style="background: rgba(0,0,0,0.4); padding: 10px; border-radius: 8px; border: 1px solid rgba(239, 68, 68, 0.3); color: #fca5a5; font-family: 'JetBrains Mono', monospace; font-size: 13px; max-height: 200px; overflow-y: auto; word-break: break-all;">无</div>
                    </div>
                </div>
            </div>
            
            <div id="retry-report-modal" style="position: fixed; inset: 0; background: rgba(0,0,0,0.8); backdrop-filter: blur(15px); display: none; align-items: center; justify-content: center; z-index: 11000;">
                <div class="progress-card" style="width: 500px; max-height: 80vh; display: flex; flex-direction: column; text-align: left; position: relative;">
                    <div style="position: absolute; top: 18px; right: 20px; cursor: pointer; color: var(--text-sub); font-size: 20px;" onclick="document.getElementById('retry-report-modal').style.display='none'">✕</div>
                    <div style="text-align:center; font-size: 40px; margin-bottom: 10px;">📬</div>
                    <h2 style="margin-bottom: 5px; font-size: 20px; color: var(--text-main); text-align:center;">重试闭环清单</h2>
                    <p style="text-align:center; font-size: 13px; color: var(--text-sub); margin-bottom: 20px;">[此操作为系统幽灵模式，未被 TDSQL 收录]</p>
                    <div style="flex: 1; overflow-y: auto;">
                        <h3 style="color: #10b981; font-size: 14px; margin-bottom: 10px;" id="retry-report-success-title">✅ 浴火重生的项 (0)：</h3>
                        <div id="retry-report-success-list" style="background: rgba(0,0,0,0.2); padding: 10px; border-radius: 8px; border: 1px solid var(--glass-border); color: #6ee7b7; font-family: 'JetBrains Mono', monospace; font-size: 13px; max-height: 150px; overflow-y: auto; margin-bottom: 20px; word-break: break-all;">无</div>
                        <h3 style="color: #ef4444; font-size: 14px; margin-bottom: 10px;" id="retry-report-fail-title">❌ 依然顽固失败 (0)：</h3>
                        <div id="retry-report-fail-list" style="background: rgba(0,0,0,0.4); padding: 10px; border-radius: 8px; border: 1px solid rgba(239, 68, 68, 0.3); color: #fca5a5; font-family: 'JetBrains Mono', monospace; font-size: 13px; max-height: 150px; overflow-y: auto; word-break: break-all;">无</div>
                    </div>
                </div>
            </div>
        `,
        gallery: `
            <div class="card" style="height: 80vh; display: flex; flex-direction: column;">
                <div class="card-title" style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px;">
                    <span>🎞️ 媒体视图库查询与解析</span>
                    <div class="btn-group" style="display: flex; gap: 10px;">
                        <button onclick="galleryAction('copy')" class="btn" style="background: #3b82f6; color: #ffffff !important; font-size: 13px; font-weight: bold; border: none;">📄 复制源文件</button>
                        <button onclick="galleryAction('delete')" class="btn" style="background: rgba(239,68,68,0.8); color: white; font-size: 13px; border: none;">🗑 销毁媒体</button>
                    </div>
                </div>
                
                <div class="input-group" style="display: flex; gap: 10px; margin-bottom: 20px;">
                    <button onclick="pickPath('dir', 'gallery-path')" class="btn" style="background:var(--card-bg); color:var(--text-main);">📂 选择包含照片/录像的目录</button>
                    <input type="text" id="gallery-path" placeholder="C:/... 媒体存放绝对位置" style="flex:1; padding: 10px; border-radius: 8px; border: 1px solid var(--glass-border); background: rgba(0,0,0,0.2); color: #fff;">
                    <button onclick="loadGallery()" class="btn btn-primary" style="background: #10b981;">📸 装载图库引擎</button>
                </div>
                
                <div style="display:flex; justify-content: space-between; margin-bottom: 15px; flex-wrap: wrap;">
                    <div style="display:flex; gap:15px;" id="gallery-filters">
                        <label style="color:var(--text-main); font-size:14px; cursor:pointer;"><input type="radio" name="galFilter" value="all" checked onchange="filterGallery('all')"> 🍎 全部分类</label>
                        <label style="color:var(--text-main); font-size:14px; cursor:pointer;"><input type="radio" name="galFilter" value="image" onchange="filterGallery('image')"> 🖼️ 仅展示照片</label>
                        <label style="color:var(--text-main); font-size:14px; cursor:pointer;"><input type="radio" name="galFilter" value="video" onchange="filterGallery('video')"> 🎬 仅呈现视频</label>
                    </div>
                    <div id="gallery-status" style="color: var(--text-sub); font-size: 13px;">尚未载入媒体目录。</div>
                </div>
                
                <div id="gallery-grid" style="flex:1; overflow-y:auto; display: grid; grid-template-columns: repeat(auto-fill, minmax(220px, 1fr)); gap: 15px; align-content: start; padding-right:10px;">
                    <!-- Gallery Items -->
                </div>
            </div>
            
            <div id="gallery-preview-modal" style="position: fixed; inset: 0; background: rgba(0,0,0,0.9); backdrop-filter: blur(15px); display: none; align-items: center; justify-content: center; z-index: 10000; flex-direction:column;">
                <div style="position: absolute; top: 30px; right: 40px; cursor: pointer; color: #fff; font-size: 30px; z-index:10001;" onclick="closeGalleryPreview()">✕</div>
                <div id="gallery-preview-content" style="max-width: 90vw; max-height: 90vh; display:flex; align-items:center; justify-content:center;"></div>
            </div>
        `
    };

    window.savePathCache = (id, val) => {
        try {
            let saved = JSON.parse(localStorage.getItem('adbPaths') || '{}');
            saved[id] = val;
            localStorage.setItem('adbPaths', JSON.stringify(saved));
        } catch (e) { }
    };

    // 全局输入框路径缓存绑定
    document.addEventListener('input', (e) => {
        const ids = ['gallery-path', 'media-save-dir', 'local-path', 'excel-path', 'remote-path'];
        if (e.target && ids.includes(e.target.id)) {
            window.savePathCache(e.target.id, e.target.value);
        }
    });

    // 路由
    document.querySelectorAll('.nav-item').forEach(item => {
        item.addEventListener('click', (e) => {
            e.preventDefault();
            const page = item.dataset.page;
            document.querySelectorAll('.nav-item').forEach(i => i.classList.remove('active'));
            item.classList.add('active');
            renderPage(page);
        });
    });

    function renderPage(name) {
        const content = document.getElementById('page-content');
        const titles = { device: "设备管理", file: "文件传输", app: "应用管理", log: "实时日志", excel: "Excel 同步", history: "历史记录", gallery: "媒体画廊系统" };
        document.getElementById('page-title').innerText = titles[name];
        content.innerHTML = pages[name] || "<h2>页面建设中...</h2>";

        try {
            let savedPaths = JSON.parse(localStorage.getItem('adbPaths') || '{}');
            for (let id of ['gallery-path', 'media-save-dir', 'local-path', 'excel-path', 'remote-path']) {
                let el = document.getElementById(id);
                if (el && savedPaths[id]) el.value = savedPaths[id];
            }
        } catch (e) { }

        if (name === 'device') refreshDevices();
        if (name === 'file') {
            loadFiles(document.getElementById('remote-path').value || '/sdcard/');
            loadLocalFiles(document.getElementById('local-path').value || 'C:/');
        }
        if (name === 'app') loadApps();
        if (name === 'history') loadHistory();
        if (name === 'gallery') {
            if (document.getElementById('gallery-path').value) {
                loadGallery();
            }
        }
    }

    // 弹窗切换
    window.toggleThemeModal = () => {
        const m = document.getElementById('theme-modal');
        if (m.style.opacity === '1' || m.classList.contains('show')) {
            m.classList.remove('show');
            m.style.opacity = '0';
            m.style.pointerEvents = 'none';
        } else {
            m.classList.add('show');
            m.style.opacity = '1';
            m.style.pointerEvents = 'auto';
        }
    };

    function getLuminance(r, g, b) {
        const a = [r, g, b].map(function (v) {
            v /= 255;
            return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4);
        });
        return a[0] * 0.2126 + a[1] * 0.7152 + a[2] * 0.0722;
    }

    // 主题色自定义
    window.changeThemeColor = (hex, el = null) => {
        document.documentElement.style.setProperty('--primary', hex);
        document.documentElement.style.setProperty('--primary-hover', hex);
        if (el) updateActiveSwatch('theme-swatches', el);

        let saved = JSON.parse(localStorage.getItem('adbTheme') || '{}');
        saved.themeColor = hex;
        localStorage.setItem('adbTheme', JSON.stringify(saved));
    };

    window.changeBgColor = (hex, el = null) => {
        document.documentElement.style.setProperty('--bg-color', hex);
        const rgb = hexToRgb(hex);
        if (rgb) {
            const lum = getLuminance(rgb.r, rgb.g, rgb.b);
            const isLight = lum > 0.35;
            document.body.classList.toggle('light-mode', isLight);

            if (isLight) {
                document.documentElement.style.setProperty('--text-main', '#1e293b');
                document.documentElement.style.setProperty('--text-sub', '#475569');
                document.documentElement.style.setProperty('--card-bg', 'rgba(255, 255, 255, 0.65)');
                document.documentElement.style.setProperty('--sidebar-bg', 'rgba(255, 255, 255, 0.8)');
                document.documentElement.style.setProperty('--glass-border', 'rgba(0, 0, 0, 0.12)');
                document.documentElement.style.setProperty('--input-bg', 'rgba(0, 0, 0, 0.05)');
                document.documentElement.style.setProperty('--input-text', '#1e293b');
                document.documentElement.style.setProperty('--nav-text', '#334155');
                document.documentElement.style.setProperty('--nav-hover-bg', 'rgba(0, 0, 0, 0.06)');
                document.documentElement.style.setProperty('--nav-active-text', '#fff');
                document.documentElement.style.setProperty('--btn-secondary-bg', 'rgba(0, 0, 0, 0.06)');
                document.documentElement.style.setProperty('--btn-secondary-text', '#334155');
                document.documentElement.style.setProperty('--code-bg', '#f1f5f9');
                document.documentElement.style.setProperty('--code-text', '#0f172a');
            } else {
                document.documentElement.style.setProperty('--text-main', '#f8fafc');
                document.documentElement.style.setProperty('--text-sub', '#94a3b8');
                document.documentElement.style.setProperty('--card-bg', `rgba(${Math.min(rgb.r + 20, 255)}, ${Math.min(rgb.g + 20, 255)}, ${Math.min(rgb.b + 20, 255)}, 0.4)`);
                document.documentElement.style.setProperty('--sidebar-bg', `rgba(${Math.max(rgb.r - 5, 0)}, ${Math.max(rgb.g - 5, 0)}, ${Math.max(rgb.b - 5, 0)}, 0.9)`);
                document.documentElement.style.setProperty('--glass-border', 'rgba(255, 255, 255, 0.1)');
                document.documentElement.style.setProperty('--input-bg', 'rgba(0, 0, 0, 0.2)');
                document.documentElement.style.setProperty('--input-text', '#fff');
                document.documentElement.style.setProperty('--nav-text', '#94a3b8');
                document.documentElement.style.setProperty('--nav-hover-bg', 'rgba(255, 255, 255, 0.05)');
                document.documentElement.style.setProperty('--nav-active-text', '#fff');
                document.documentElement.style.setProperty('--btn-secondary-bg', 'rgba(255, 255, 255, 0.05)');
                document.documentElement.style.setProperty('--btn-secondary-text', '#f8fafc');
                document.documentElement.style.setProperty('--code-bg', '#020617');
                document.documentElement.style.setProperty('--code-text', '#10b981');
            }
        }
        if (el) updateActiveSwatch('bg-swatches', el);

        let saved = JSON.parse(localStorage.getItem('adbTheme') || '{}');
        saved.bgColor = hex;
        localStorage.setItem('adbTheme', JSON.stringify(saved));
    };

    window.updateActiveSwatch = (containerId, activeEl) => {
        document.querySelectorAll(`#${containerId} .swatch`).forEach(s => s.classList.remove('active'));
        if (activeEl) activeEl.classList.add('active');
    };

    function hexToRgb(hex) {
        let result = /^#?([a-f\d]{2})([a-f\d]{2})([a-f\d]{2})$/i.exec(hex);
        return result ? { r: parseInt(result[1], 16), g: parseInt(result[2], 16), b: parseInt(result[3], 16) } : null;
    }

    // ================= 初始化渲染 =================
    const themeColors = [
        '#f43f5e', '#ec4899', '#d946ef', '#a855f7', '#8b5cf6',
        '#6366f1', '#3b82f6', '#0ea5e9', '#06b6d4', '#14b8a6',
        '#10b981', '#84cc16', '#eab308', '#f59e0b', '#f97316'
    ];
    const bgColorGroups = [
        { label: '🌑 深邃暗夜', colors: ['#020617', '#0a0a0a', '#18181b', '#0f172a', '#1e1b4b'] },
        { label: '🌊 冷调商务', colors: ['#172554', '#0c4a6e', '#164e63', '#022c22', '#134e4a'] },
        { label: '🔥 暖色潮流', colors: ['#450a0a', '#7c2d12', '#422006', '#3f112e', '#374151'] },
        { label: '🌈 活力彩色', colors: ['#064e3b', '#065f46', '#1e3a5f', '#1e40af', '#854d0e'] },
        { label: '☀️ 明亮模式', colors: ['#ffffff', '#f8fafc', '#f1f5f9', '#eff6ff', '#fdf4ff'] }
    ];

    // Render theme color swatches
    const themeContainer = document.getElementById('theme-swatches');
    themeContainer.innerHTML = themeColors.map((c, i) => `
        <div class="swatch ${i === 6 ? 'active' : ''}" style="background: ${c};" onclick="changeThemeColor('${c}', this)"></div>
    `).join('');

    // Render grouped background swatches
    const bgContainer = document.getElementById('bg-swatches');
    bgContainer.style.display = 'block';
    bgContainer.innerHTML = bgColorGroups.map(group => {
        const swatches = group.colors.map(c =>
            `<div class="swatch" style="background: ${c}; ${group.label.includes('明亮') ? 'border: 1px solid #e2e8f0;' : ''}" onclick="changeBgColor('${c}', this)"></div>`
        ).join('');
        return `
            <div style="margin-bottom: 12px;">
                <div style="font-size: 11px; color: var(--text-sub); margin-bottom: 6px; font-weight: 500;">${group.label}</div>
                <div style="display: flex; gap: 8px; flex-wrap: wrap;">${swatches}</div>
            </div>
        `;
    }).join('');

    setTimeout(() => {
        let savedTheme = JSON.parse(localStorage.getItem('adbTheme') || '{}');
        let defaultThemeColor = savedTheme.themeColor || '#3b82f6';
        let defaultBgColor = savedTheme.bgColor || '#020617';

        let themeSwatches = document.querySelectorAll('#theme-swatches .swatch');
        let bgSwatches = document.querySelectorAll('#bg-swatches .swatch');

        let targetThemeEl = Array.from(themeSwatches).find(el => el.style.background.replace(/\s+/g, '') === hexToRgbStr(defaultThemeColor)) || themeSwatches[6];
        if (targetThemeEl) window.changeThemeColor(defaultThemeColor, targetThemeEl);

        let targetBgEl = Array.from(bgSwatches).find(el => el.style.background.replace(/\s+/g, '') === hexToRgbStr(defaultBgColor)) || bgSwatches[0];
        if (targetBgEl) window.changeBgColor(defaultBgColor, targetBgEl);
    }, 100);

    function hexToRgbStr(hex) {
        let result = hexToRgb(hex);
        return result ? `rgb(${result.r}, ${result.g}, ${result.b})` : '';
    }

    // 所有的函数全部注册完成后，再在底部执行初始化
    // ================= 设备 & 通用 Api =================
    // Auto-polling for device connection
    setInterval(() => {
        if (document.querySelector('.nav-item[data-page="device"]').classList.contains('active')) {
            window.refreshDevices();
        } else {
            // still fetch quietly to update the sidebar badge
            fetch('/api/devices').then(res => res.json()).then(data => {
                const status = document.getElementById('device-status');
                if (data.devices.length > 0) {
                    status.innerText = `● ${data.devices.length}个连接`;
                    status.className = 'status-badge connected';
                } else {
                    status.innerText = `● 未连接`;
                    status.className = 'status-badge disconnected';
                }
            }).catch(() => { });
        }
    }, 2000);

    window.refreshDevices = async () => {
        try {
            const res = await fetch('/api/devices');
            const data = await res.json();
            const list = document.getElementById('device-list');
            const status = document.getElementById('device-status');

            if (data.devices.length > 0) {
                list.innerHTML = data.devices.map(d => `<div class="device-item">${d} <span class="badge">Online</span></div>`).join('');
                status.innerText = `● ${data.devices.length}个连接`;
                status.className = 'status-badge connected';
            } else {
                if (list) list.innerHTML = `<div class="empty">未发现可用设备</div>`;
                status.innerText = `● 未连接`;
                status.className = 'status-badge disconnected';
            }
        } catch (e) {
            console.error(e);
        }
    };

    let selectedFiles = { remote: new Set(), local: new Set() };

    const renderFileList = (listId, files, path, side) => {
        const list = document.getElementById(listId);
        selectedFiles[side].clear();
        list.innerHTML = files.map(f => `
            <div class="file-row" style="cursor:pointer; padding:8px; border-bottom:1px solid rgba(255,255,255,0.05); display:flex; justify-content:space-between; align-items:center;" 
                 onclick="toggleFileSelect(this, '${f.name}', '${side}')" 
                 ondblclick="${f.is_dir ? (side === 'remote' ? `loadFiles('${path}${f.name}/')` : `loadLocalFiles('${path}${f.name}/')`) : ''}">
                <span style="display:flex; align-items:center; gap:10px;"><input type="checkbox" style="pointer-events:none;"> ${f.is_dir ? '📁' : '📄'} ${f.name}</span>
                <span class="file-size" style="color:var(--text-sub); font-size:12px;">${f.size || '-'}</span>
            </div>
        `).join('');
    };

    window.toggleFileSelect = (el, name, side) => {
        const checkbox = el.querySelector('input');
        if (selectedFiles[side].has(name)) {
            selectedFiles[side].delete(name);
            el.style.background = 'transparent';
            checkbox.checked = false;
        } else {
            selectedFiles[side].add(name);
            el.style.background = 'rgba(59, 130, 246, 0.3)';
            checkbox.checked = true;
        }
    }

    window.loadFiles = async (path) => {
        document.getElementById('remote-path').value = path;
        const res = await fetch(`/api/files/remote?path=${encodeURIComponent(path)}`);
        const data = await res.json();
        const list = document.getElementById('file-list');
        if (data.error) return list.innerHTML = `<div class="error">${data.error}</div>`;
        renderFileList('file-list', data.files, path, 'remote');
    };

    window.loadLocalFiles = async (path) => {
        document.getElementById('local-path').value = path.replace(/\\\\/g, '/');
        if (!document.getElementById('local-path').value.endsWith('/')) document.getElementById('local-path').value += '/';
        const normPath = document.getElementById('local-path').value;
        const res = await fetch(`/api/files/local?path=${encodeURIComponent(normPath)}`);
        const data = await res.json();
        const list = document.getElementById('local-file-list');
        if (data.error) return list.innerHTML = `<div class="error">${data.error}</div>`;
        renderFileList('local-file-list', data.files, normPath, 'local');
    };

    window.transferFiles = async (action) => {
        const side = action === 'push' ? 'local' : 'remote';
        const items = Array.from(selectedFiles[side]);
        if (items.length === 0) return alert('请选择要传输的文件');
        await fetch('/api/files/action', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                action,
                items,
                local_path: document.getElementById('local-path').value,
                remote_path: document.getElementById('remote-path').value
            })
        });
        alert('传输完成');
        loadFiles(document.getElementById('remote-path').value);
        loadLocalFiles(document.getElementById('local-path').value);
    }

    window.deleteFiles = async (side) => {
        const items = Array.from(selectedFiles[side]);
        if (items.length === 0) return alert('请选择要删除的文件');
        if (!confirm(`确认删除这 ${items.length} 个文件吗？`)) return;
        await fetch('/api/files/action', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                action: 'delete',
                side,
                items,
                local_path: document.getElementById('local-path').value,
                remote_path: document.getElementById('remote-path').value
            })
        });
        if (side === 'remote') loadFiles(document.getElementById('remote-path').value);
        else loadLocalFiles(document.getElementById('local-path').value);
    }

    // ================= 应用管理 =================
    window.pickPaths = async (type, targetId) => {
        const res = await fetch(`/api/dialog/${type}`);
        const data = await res.json();
        if (data.paths && data.paths.length > 0) {
            const raw = data.paths.join(';');
            document.getElementById(targetId).value = raw;
            document.getElementById(targetId).dataset.raw = JSON.stringify(data.paths);
            if (window.savePathCache) window.savePathCache(targetId, raw);
        }
    };

    window.pickPath = async (type, targetId) => {
        const res = await fetch(`/api/dialog/${type}`);
        const data = await res.json();
        if (data.path) {
            document.getElementById(targetId).value = data.path;
            if (window.savePathCache) window.savePathCache(targetId, data.path);
        }
    };

    window.selectAllApps = () => {
        const checkboxes = document.querySelectorAll('#app-list-container input[type="checkbox"]');
        if (checkboxes.length === 0) return;
        const state = !checkboxes[0].checked;
        checkboxes.forEach(cb => cb.checked = state);
    };

    window.loadApps = async () => {
        const res = await fetch('/api/apps/list');
        const data = await res.json();
        const container = document.getElementById('app-list-container');
        if (!container) return;
        container.innerHTML = data.packages.map(p => `
            <label style="display:flex; align-items:center; gap:8px; cursor:pointer; color: #fff; padding: 5px; border-bottom: 1px solid rgba(255,255,255,0.05); transition: background 0.2s;" onmouseover="this.style.background='rgba(59,130,246,0.3)'" onmouseout="this.style.background='transparent'">
                <input type="checkbox" value="${p}" style="cursor:pointer;" onclick="event.stopPropagation();">
                <span onclick="document.getElementById('pkg-input').value='${p}'; event.stopPropagation();" style="flex:1;">${p}</span>
            </label>
        `).join('');
    };

    window.LiquidProgress = {
        interval: null,
        isCancelled: false,
        isMinimized: false,
        show: function (title) {
            this.isCancelled = false;
            this.isMinimized = false;
            document.getElementById('mini-progress-widget').style.display = 'none';
            document.getElementById('progress-title').innerText = title;
            document.getElementById('mini-progress-title').innerText = title;
            document.getElementById('liquid-bar').style.width = '0%';
            document.getElementById('mini-liquid-bar').style.width = '0%';
            document.getElementById('progress-percentage').innerText = '0%';
            document.getElementById('mini-progress-percent').innerText = '0%';
            document.getElementById('progress-text').innerText = '准备中...';
            document.getElementById('liquid-progress-modal').classList.add('show');
        },
        update: function (percent, text) {
            document.getElementById('liquid-bar').style.width = percent + '%';
            document.getElementById('mini-liquid-bar').style.width = percent + '%';
            if (percent >= 0) {
                let pText = Math.round(percent) + '%';
                document.getElementById('progress-percentage').innerText = pText;
                document.getElementById('mini-progress-percent').innerText = pText;
            }
            if (text) document.getElementById('progress-text').innerText = text;
        },
        minimize: function () {
            this.isMinimized = true;
            document.getElementById('liquid-progress-modal').classList.remove('show');
            document.getElementById('mini-progress-widget').style.display = 'block';
        },
        maximize: function () {
            this.isMinimized = false;
            document.getElementById('mini-progress-widget').style.display = 'none';
            if (!this.isCancelled) document.getElementById('liquid-progress-modal').classList.add('show');
        },
        cancel: async function () {
            if (confirm("确定要取消当前的所有批量任务吗？")) {
                this.isCancelled = true;
                if (window.currentActiveTaskId) {
                    await fetch('/api/tasks/cancel', {
                        method: 'POST', headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ task_id: window.currentActiveTaskId })
                    });
                }
                this.hide();
            }
        },
        hide: function () {
            document.getElementById('liquid-progress-modal').classList.remove('show');
            document.getElementById('mini-progress-widget').style.display = 'none';
            this.stopSimulate();
        },
        simulate: function (targetPercent = 90, delay = 200) {
            let current = 0;
            this.interval = setInterval(() => {
                current += (targetPercent - current) * 0.1;
                if (current > targetPercent - 1) current = targetPercent;
                this.update(current);
            }, delay);
        },
        stopSimulate: function () {
            if (this.interval) clearInterval(this.interval);
        }
    };

    window.uploadHistoryLog = async (action_type, total, success, fail, target_apps, failed_apps, start_time_ms = 0) => {
        let finalActionName = action_type;
        let action_status = 0;
        if (action_type.includes('安装')) action_status = 1;
        else if (action_type.includes('卸载')) action_status = 2;
        else if (action_type.includes('清理')) action_status = 3;

        if (start_time_ms) {
            let elapsed = Math.max(0, Math.round((Date.now() - start_time_ms) / 1000));
            let m = Math.floor(elapsed / 60);
            let s = elapsed % 60;
            finalActionName += m > 0 ? ` (用时 ${m}分${s}秒)` : ` (用时 ${s}秒)`;
        }
        try {
            await fetch('/api/logs/history', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ action_type: finalActionName, action_status, total_count: total, success_count: success, fail_count: fail, target_apps, failed_apps })
            });
        } catch (e) { console.error("History sync failed", e); }
    };

    window.historyDataCache = [];
    window.currentHistoryPage = 1;
    window.currentHistoryFilter = 'all';

    window.setHistoryFilter = (type) => {
        window.currentHistoryFilter = type;
        const types = ['all', 'install', 'uninstall', 'clear'];
        types.forEach(t => {
            const btn = document.getElementById('hf-' + t);
            if (btn) {
                if (t === type) {
                    btn.style.background = '#3b82f6';
                    btn.style.color = '#fff';
                    btn.style.fontWeight = '600';
                } else {
                    btn.style.background = 'transparent';
                    btn.style.color = 'var(--text-sub)';
                    btn.style.fontWeight = '500';
                }
            }
        });
        loadHistory(1);
    };

    window.loadHistory = async (page = 1) => {
        window.currentHistoryPage = page;
        const list = document.getElementById('history-list');
        if (!list) return;
        list.innerHTML = '<div style="color:var(--text-sub);">正在拉取云端 TDSQL 数据库记录...</div>';
        try {
            const res = await fetch(`/api/logs/history?page=${page}&limit=10&type=${window.currentHistoryFilter || 'all'}`);
            const data = await res.json();
            if (data.error) { list.innerHTML = '<span style="color:var(--danger)">错误: ' + data.error + '</span>'; return; }
            window.historyDataCache = data.logs;

            const pagination = document.getElementById('history-pagination');
            if (data.logs.length === 0) {
                list.innerHTML = '<div style="color:var(--text-sub);">暂无记录</div>';
                if (pagination) pagination.innerHTML = '';
                return;
            }

            list.innerHTML = data.logs.map((log, idx) => `
                <div style="background: rgba(0,0,0,0.2); border: 1px solid var(--glass-border); border-radius: 8px; padding: 15px; margin-bottom: 10px; display: flex; justify-content: space-between; align-items: center;">
                    <div>
                        <div style="font-weight: bold; color: var(--text-main); margin-bottom: 8px;">${log.action_type} <span style="font-size: 12px; color: var(--text-sub); margin-left: 10px; font-weight:normal;">${log.action_time}</span></div>
                        <div style="font-size: 13px; color: var(--text-sub);">
                            📱 设备机型: <span style="color: #60a5fa">${log.device_model || '未知设备'}</span> | 
                            总数: <span style="color: var(--text-main);">${log.total_count}</span> | 
                            成功: <span style="color: var(--success);">${log.success_count}</span> | 
                            失败: <span style="color: var(--danger); font-weight:bold;">${log.fail_count}</span>
                        </div>
                    </div>
                    <div>
                        <button onclick="showHistoryDetails(${idx})" class="btn" style="background: var(--card-bg); border: 1px solid var(--glass-border); color: var(--text-main); padding: 6px 16px;">🔍 查阅明细</button>
                    </div>
                </div>
            `).join('');

            if (pagination) {
                const totalPages = Math.ceil(data.total / data.limit) || 1;
                let pagesHtml = '';
                let maxVisiblePages = 5;
                let startP = Math.max(1, page - 2);
                let endP = Math.min(totalPages, startP + maxVisiblePages - 1);
                if (endP - startP + 1 < maxVisiblePages) {
                    startP = Math.max(1, endP - maxVisiblePages + 1);
                }
                for (let i = startP; i <= endP; i++) {
                    let isActive = i === page ? 'background:#3b82f6;color:#fff;' : 'background:transparent;color:var(--text-sub); border:1px solid var(--glass-border);';
                    pagesHtml += `<button onclick="loadHistory(${i})" class="btn" style="${isActive} padding:4px 10px; margin:0 3px;">${i}</button>`;
                }

                pagination.innerHTML = `
                    <button onclick="loadHistory(${page - 1})" ${page <= 1 ? 'disabled' : ''} class="btn" style="background:var(--card-bg); color: ${page <= 1 ? '#666' : '#fff'}; border: 1px solid var(--glass-border); padding:4px 10px;">< 上一页</button>
                    <div style="flex:1; display:flex; justify-content:center; align-items:center;">
                        ${startP > 1 ? '<span style="color:#666; margin-right:5px;">...</span>' : ''}
                        ${pagesHtml}
                        ${endP < totalPages ? '<span style="color:#666; margin-left:5px;">...</span>' : ''}
                        <span style="color:var(--text-sub); margin-left: 10px; font-size:12px;">(共 ${data.total} 条)</span>
                    </div>
                    <button onclick="loadHistory(${page + 1})" ${page >= totalPages ? 'disabled' : ''} class="btn" style="background:var(--card-bg); color: ${page >= totalPages ? '#666' : '#fff'}; border: 1px solid var(--glass-border); padding:4px 10px;">下一页 ></button>
                `;
            }

        } catch (e) {
            list.innerHTML = '<span style="color:var(--danger)">加载失败: ' + e.message + '</span>';
        }
    };

    window.showToast = (msg, type = 'success') => {
        const toastId = 'toast-' + Date.now();
        const color = type === 'success' ? '#10b981' : '#ef4444';
        const icon = type === 'success' ? '✅' : '❌';

        let container = document.getElementById('toast-container');
        if (!container) {
            container = document.createElement('div');
            container.id = 'toast-container';
            container.style.cssText = 'position: fixed; top: 20px; right: 20px; z-index: 99999; display: flex; flex-direction: column; gap: 10px; pointer-events: none;';
            document.body.appendChild(container);
        }

        const el = document.createElement('div');
        el.id = toastId;
        el.style.cssText = `
            pointer-events: auto;
            background: rgba(0,0,0,0.8);
            backdrop-filter: blur(10px);
            border-left: 4px solid ${color};
            color: #fff;
            padding: 15px 20px;
            border-radius: 8px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.3);
            display: flex;
            align-items: center;
            gap: 15px;
            transform: translateX(120%);
            transition: all 0.3s cubic-bezier(0.68, -0.55, 0.265, 1.55);
            min-width: 250px;
            max-width: 400px;
        `;

        el.innerHTML = `
            <div style="font-size: 20px;">${icon}</div>
            <div style="flex: 1; font-size: 14px; line-height: 1.4;">${msg}</div>
            <div style="cursor: pointer; font-size: 18px; color: #aaa;" onclick="document.getElementById('${toastId}').remove()">✕</div>
        `;

        container.appendChild(el);

        requestAnimationFrame(() => {
            el.style.transform = 'translateX(0)';
        });

        setTimeout(() => {
            const current = document.getElementById(toastId);
            if (current) {
                current.style.transform = 'translateX(120%)';
                current.style.opacity = '0';
                setTimeout(() => { if (current.parentNode) current.remove(); }, 300);
            }
        }, 3000);
    };

    window.showHistoryDetails = (idx) => {
        const log = window.historyDataCache[idx];
        if (!log) return;

        let isInstall = (log.action_status === 1) || (log.action_type && log.action_type.includes('安装'));
        let tStr = log.target_apps && log.target_apps.length > 0 ? log.target_apps.join('<br>') : '无';

        let failContainer = document.getElementById('history-fail-list');
        if (log.failed_apps && log.failed_apps.length > 0) {
            if (isInstall) {
                failContainer.innerHTML = log.failed_apps.map((f, i) => `
                    <label style="display:flex; align-items:flex-start; gap:8px; cursor:pointer; margin-bottom:5px;">
                        <input type="checkbox" class="retry-cb" value="${encodeURIComponent(f)}" style="margin-top:2px;" checked>
                        <span style="flex:1;">${f}</span>
                    </label>
                `).join('');
            } else {
                failContainer.innerHTML = log.failed_apps.join('<br>');
            }
        } else {
            failContainer.innerHTML = '无';
        }

        document.getElementById('history-success-list').innerHTML = tStr;
        document.getElementById('history-retry-btn').style.display = (isInstall && log.failed_apps && log.failed_apps.length > 0) ? 'block' : 'none';

        const m = document.getElementById('history-details-modal');
        m.style.display = 'flex';
    };

    window.closeHistoryDetails = () => {
        const m = document.getElementById('history-details-modal');
        m.style.display = 'none';
    };

    window.retryFailedApps = async () => {
        const checked = document.querySelectorAll('.retry-cb:checked');
        const pkgs = Array.from(checked).map(c => decodeURIComponent(c.value).replace(' [人为终止跳过]', ''));
        if (pkgs.length === 0) return alert("请先勾选需要重试的应用(APK路径)！");
        if (!confirm(`此操作将通过免痕闭环启动 ${pkgs.length} 个任务的安装重试，确认起飞？`)) return;

        closeHistoryDetails();
        LiquidProgress.show('幽灵指令重装中...');
        const res = await fetch('/api/tasks/start', {
            method: 'POST', headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ action: 'install', items: pkgs, skip_log: true })
        });
        const data = await res.json();
        if (data.task_id) {
            window.currentActiveTaskId = data.task_id;
            window.isRetryTask = true;
        }
    };

    window.showRetryReport = async (taskId) => {
        try {
            const res = await fetch(`/api/tasks/report?task_id=${taskId}`);
            const data = await res.json();
            if (data.error) return;

            document.getElementById('retry-report-modal').style.display = 'flex';
            document.getElementById('retry-report-success-title').innerText = `✅ 浴火重生的项 (${data.success})：`;
            document.getElementById('retry-report-fail-title').innerText = `❌ 依然顽固失败 (${data.fail})：`;

            // Derive successfully processed items
            let failedSet = new Set(data.failed_items);
            let successes = data.target.filter(x => !failedSet.has(x));

            document.getElementById('retry-report-success-list').innerHTML = successes.length > 0 ? successes.join('<br>') : '无';
            document.getElementById('retry-report-fail-list').innerHTML = data.failed_items.length > 0 ? data.failed_items.join('<br>') : '无';
        } catch (e) { }
    }

    window.appAction = async (action, pkg = null) => {
        const actionStartTime = Date.now();
        pkg = pkg || document.getElementById('pkg-input').value;
        if (!pkg) return window.showToast("请输入包名", "error");
        let isUninstall = action === 'uninstall';
        if (isUninstall) {
            LiquidProgress.show('正在卸载...');
            LiquidProgress.simulate();
            LiquidProgress.update(-1, `包名: ${pkg}`);
        }
        const res = await fetch('/api/apps/action', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ action, pkg })
        });
        const data = await res.json();

        let out = data.output || "";
        if (isUninstall) {
            const isSuccess = out.includes('Success');
            LiquidProgress.stopSimulate();
            LiquidProgress.update(100, isSuccess ? '完成!' : '卸载失败');
            uploadHistoryLog('单体卸载', 1, isSuccess ? 1 : 0, isSuccess ? 0 : 1, [pkg], isSuccess ? [] : [pkg], actionStartTime);
            setTimeout(() => { LiquidProgress.hide(); loadApps(); }, 800);

            if (isSuccess) window.showToast("✅ 应用 [" + pkg + "] 卸载成功", "success");
            else window.showToast("❌ 卸载失败: 未找到目标APP或系统应用受保护", "error");
        } else {
            if (action === 'launch') {
                if (out.includes('Events injected')) window.showToast("✅ 激动人心！应用 [" + pkg + "] 已成功启动", "success");
                else window.showToast("❌ 无法启动应用，请查对包名是否存在", "error");
            } else if (action === 'clear') {
                if (out.includes('Success')) window.showToast("✅ 应用数据已深度清空！", "success");
                else window.showToast("❌ 数据清空失败 / 目标不存在", "error");
            } else {
                if (out.includes('Failure') || data.error) window.showToast("❌ 意外异常: " + (data.error || out), "error");
                else window.showToast("✅ 操作成功", "success");
            }
        }
    };

    window.batchAppAction = async (action) => {
        const checkboxes = document.querySelectorAll('#app-list-container input[type="checkbox"]:checked');
        const pkgs = Array.from(checkboxes).map(cb => cb.value);
        if (pkgs.length === 0) return alert("请先勾选需要操作的应用");
        if (!confirm(`确定要对 ${pkgs.length} 个应用执行批量操作吗？`)) return;

        let isBatch = action === 'uninstall' || action === 'clear';
        if (isBatch) LiquidProgress.show(action === 'uninstall' ? '批量卸载中...' : '批量清空中...');

        const res = await fetch('/api/tasks/start', {
            method: 'POST', headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ action, items: pkgs })
        });
        const data = await res.json();
        if (data.task_id) window.currentActiveTaskId = data.task_id;
    };

    window.pasteToPkgInput = async () => {
        try {
            const text = await navigator.clipboard.readText();
            if (text) document.getElementById('pkg-input').value = text.trim();
        } catch (e) {
            alert('读取剪贴板保护，请确认浏览器拥有存取权限');
        }
    };

    window.pasteClipboardToUninstall = async () => {
        try {
            const text = await navigator.clipboard.readText();
            if (text) {
                document.getElementById('manual-uninstall-list').value = text;
                alert('已从剪贴板覆盖源数据!');
            } else {
                alert('剪贴板中没有文本内容');
            }
        } catch (e) {
            alert('读取剪贴板失败，请确认浏览器拥有存取权限! details: ' + e);
        }
    };

    window.manualBatchUninstall = async () => {
        const text = document.getElementById('manual-uninstall-list').value;
        const pkgs = text.split(/\r?\n/).map(p => p.trim()).filter(p => p);
        if (pkgs.length === 0) return alert("请在文本框中输入或粘贴包名");
        if (!confirm(`确定要执行批量卸载 ${pkgs.length} 个应用吗？`)) return;

        LiquidProgress.show('多行执行卸载中...');
        const res = await fetch('/api/tasks/start', {
            method: 'POST', headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ action: 'uninstall', items: pkgs })
        });
        const data = await res.json();
        if (data.task_id) window.currentActiveTaskId = data.task_id;
    };

    window.installApp = async () => {
        const actionStartTime = Date.now();
        const path = document.getElementById('apk-path').value;
        if (!path) return window.showToast("请输入APK路径", "error");

        LiquidProgress.show('安装单个应用...');
        LiquidProgress.update(0, `解析包: ${path.split(/[\\\\/]/).pop()}`);
        LiquidProgress.simulate(90, 300);

        const res = await fetch('/api/apps/action', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ action: 'install', path })
        });
        const data = await res.json();
        const out = data.output || "";
        const isSuccess = out.includes('Success');

        LiquidProgress.stopSimulate();
        LiquidProgress.update(100, isSuccess ? '完成!' : '安装失败');
        uploadHistoryLog('单个安装', 1, isSuccess ? 1 : 0, isSuccess ? 0 : 1, [path], isSuccess ? [] : [path], actionStartTime);

        setTimeout(() => {
            LiquidProgress.hide();
            if (isSuccess) window.showToast(`✅ 应用 [${path.split(/[\\\\/]/).pop()}] 安装成功`, "success");
            else window.showToast(`❌ 安装失败: ${data.error || out.trim()}`, "error");
            loadApps();
        }, 800);
    };

    window.batchInstallApps = async () => {
        const el = document.getElementById('batch-apk-paths');
        const rawPaths = el.dataset.raw ? JSON.parse(el.dataset.raw) : [];
        if (rawPaths.length === 0) return alert("请先点击左侧按钮选择多个 APK 文件");
        if (!confirm(`确定要安装选择的 ${rawPaths.length} 个 APK 吗？此操作将耗费一定时间。刷新页面不会中断任务。`)) return;

        LiquidProgress.show('后台批量安装中...');
        const res = await fetch('/api/tasks/start', {
            method: 'POST', headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ action: 'install', items: rawPaths })
        });
        const data = await res.json();
        if (data.task_id) window.currentActiveTaskId = data.task_id;
    };

    // ================= 其他动作 =================
    window.deviceAction = async (action, arg = '') => {
        const res = await fetch('/api/device/action', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ action, arg })
        });
        const data = await res.json();
        alert(data.output || "指令已发送");
    };

    window.executeRawCmd = async () => {
        const cmd = document.getElementById('raw-cmd-input').value;
        if (!cmd) return;
        const outBox = document.getElementById('raw-cmd-output');
        outBox.innerHTML = "命令执行中...";
        const res = await fetch('/api/raw_cmd', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ cmd })
        });
        const data = await res.json();
        outBox.innerHTML = data.error ? `<span style="color: #ef4444">${data.error}</span>` : data.output;
    };

    window.sendText = async () => {
        const txt = document.getElementById('text-input').value;
        if (!txt) return;
        await window.deviceAction('text', txt);
    };

    window.manageScreenrecord = async (mode) => {
        const saveDir = document.getElementById('media-save-dir') ? document.getElementById('media-save-dir').value : '';
        if (mode === 'start') {
            await fetch('/api/screenrecord/start', { method: 'POST' });
            document.getElementById('btn-record-start').style.display = 'none';
            document.getElementById('btn-record-stop').style.display = 'inline-block';
        } else {
            document.getElementById('btn-record-stop').innerText = "⏹ 正在捕获导出...";
            const res = await fetch('/api/screenrecord/stop', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ save_dir: saveDir })
            });
            const data = await res.json();
            document.getElementById('btn-record-stop').style.display = 'none';
            document.getElementById('btn-record-start').style.display = 'inline-block';
            document.getElementById('btn-record-stop').innerText = "⏹ 停止并保存";
            if (data.success) alert("录像已成功截取存放至:\n" + data.filename);
            else alert("获取录像超时截断失败!");
        }
    };

    window.executeAction = async (action) => {
        if (action === 'screenshot') {
            const saveDir = document.getElementById('media-save-dir') ? document.getElementById('media-save-dir').value : '';
            const res = await fetch('/api/screenshot', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ save_dir: saveDir })
            });
            const data = await res.json();
            alert("截图捕获写入成功:\n" + (data.filename || "本目录"));
        }
    };

    window.startScrcpy = async () => {
        await fetch('/api/scrcpy', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ no_audio: false })
        });
    };

    // ================= Excel 同步 =================
    window.syncExcel = async () => {
        const path = document.getElementById('excel-path').value;
        const logBox = document.getElementById('excel-logs');
        logBox.innerHTML = "正在启动同步任务...\n";
        const res = await fetch('/api/excel/sync', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ path })
        });
        const data = await res.json();
        if (data.success) {
            logBox.innerHTML += data.logs.join('\n') + "\n✅ 同步完成！";
        } else {
            logBox.innerHTML += "❌ 发生错误: " + data.error;
        }
    };

    let logcatSource = null;
    window.startLogcat = () => {
        const output = document.getElementById('log-output');
        output.innerHTML = "正在连接 Logcat 流...\n";
        if (logcatSource) logcatSource.close();
        logcatSource = new EventSource('/api/logcat/stream');
        logcatSource.onmessage = (e) => {
            const data = JSON.parse(e.data);
            const line = document.createElement('div');
            line.textContent = data.line;
            output.appendChild(line);
            output.scrollTop = output.scrollHeight;
        };
    };

    window.stopLogcat = () => {
        if (logcatSource) {
            logcatSource.close();
            document.getElementById('log-output').innerHTML += "\n🛑 已停止抓取。";
        }
    };

    // ================= 媒体画廊模块 (Gallery) =================
    let galleryData = [];
    let gallerySelectedDirs = new Set();

    window.loadGallery = async () => {
        const path = document.getElementById('gallery-path').value;
        if (!path) return alert("请输入或通过顶栏按钮选择媒体存放的绝对目录");
        const status = document.getElementById('gallery-status');
        status.innerText = "检索媒体结构中...";
        const res = await fetch('/api/gallery/list', {
            method: 'POST', headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ path: path.trim() })
        });
        const data = await res.json();
        if (data.error) {
            status.innerText = "目录结构载入失败: " + data.error;
            return;
        }
        galleryData = data.files;
        gallerySelectedDirs.clear();
        filterGallery(document.querySelector('input[name="galFilter"]:checked').value);
    };

    window.filterGallery = (type) => {
        const grid = document.getElementById('gallery-grid');
        const status = document.getElementById('gallery-status');
        if (!galleryData || galleryData.length === 0) {
            status.innerText = "该目录下尚未监测到支持的图片或媒体文件。";
            grid.innerHTML = '';
            return;
        }

        let filtered = galleryData;
        if (type === 'image') filtered = galleryData.filter(i => i.type === 'image');
        if (type === 'video') filtered = galleryData.filter(i => i.type === 'video');

        status.innerText = `实时查询共命中 ${galleryData.length} 个媒体，当前过滤展示 ${filtered.length} 项`;

        grid.innerHTML = filtered.map((f, idx) => {
            const encodedPath = encodeURIComponent(f.path);
            const isVid = f.type === 'video';
            const srcUrl = `/api/gallery/serve?path=${encodedPath}`;

            return `
                <div class="gallery-item-card" style="border: 1px solid var(--glass-border); border-radius: 8px; overflow: hidden; background: rgba(0,0,0,0.3); transition: 0.3s; position: relative;">
                    <div style="height: 140px; background: #000; overflow: hidden; display: flex; align-items: center; justify-content: center; cursor: pointer;" onclick="showGalleryPreview('${encodedPath}', '${f.type}')">
                        ${isVid ? `<video src="${srcUrl}#t=1.0" preload="metadata" style="max-width:100%; max-height:100%; object-fit: cover; opacity:0.8;"></video>
                                  <div style="position:absolute; top: 40px; font-size:40px; opacity:0.6; pointer-events:none;">▶</div>`
                    : `<img src="${srcUrl}" loading="lazy" style="max-width: 100%; max-height: 100%; object-fit: cover;">`}
                    </div>
                    <div style="padding: 10px; display: flex; justify-content: space-between; align-items: center;">
                        <div style="overflow: hidden; text-overflow: ellipsis; white-space: nowrap; font-size: 12px; color: var(--text-main); flex:1; margin-right: 10px;" title="${f.name}">${f.name}</div>
                        <input type="checkbox" style="cursor:pointer; width:16px; height:16px;" onchange="toggleGallerySelect(this, '${f.path.replace(/\\/g, '\\\\')}')">
                    </div>
                    <div style="position: absolute; top: 8px; left: 8px; background: rgba(0,0,0,0.7); color: #fff; padding: 3px 8px; border-radius: 4px; font-size: 11px;">
                        ${f.size}
                    </div>
                </div>
            `;
        }).join('');
    };

    window.toggleGallerySelect = (chk, path) => {
        if (chk.checked) gallerySelectedDirs.add(path);
        else gallerySelectedDirs.delete(path);
    };

    window.galleryAction = async (action) => {
        const paths = Array.from(gallerySelectedDirs);
        if (paths.length === 0) return alert("请在下方列表中勾选至少一个媒体源");

        if (action === 'delete') {
            if (!confirm(`【危】将永久抹除电脑磁盘上的这 ${paths.length} 个实体文件，确认不可逆操作？`)) return;
            const res = await fetch('/api/gallery/delete', {
                method: 'POST', headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ paths })
            });
            const data = await res.json();
            alert(`已安全且强制销毁了 ${data.deleted} 处数据来源`);
            loadGallery();
        } else if (action === 'copy') {
            const res = await fetch('/api/gallery/copy', {
                method: 'POST', headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ paths })
            });
            const data = await res.json();
            if (data.success) alert("✅ 已无损复刻至系统剪贴板！请前往任意编辑器/文件夹/微信按下 Ctrl+V 投递内容！");
            else alert("底层剪贴板抛出异常: " + data.error);
        }
    };

    window.showGalleryPreview = (encPath, type) => {
        const srcUrl = `/api/gallery/serve?path=${encPath}`;
        const content = document.getElementById('gallery-preview-content');
        if (type === 'video') {
            content.innerHTML = `<video src="${srcUrl}" controls autoplay style="max-width: 100%; max-height: 100%; border-radius:8px; box-shadow: 0 0 20px rgba(0,0,0,0.5);"></video>`;
        } else {
            content.innerHTML = `<img src="${srcUrl}" style="max-width: 100%; max-height: 100%; border-radius:8px; box-shadow: 0 0 20px rgba(0,0,0,0.5);">`;
        }
        document.getElementById('gallery-preview-modal').style.display = 'flex';
    };

    window.closeGalleryPreview = () => {
        document.getElementById('gallery-preview-content').innerHTML = ''; // 保证中断底层加载机制
        document.getElementById('gallery-preview-modal').style.display = 'none';
    };

    // Background Task Polling Heartbeat
    setInterval(async () => {
        try {
            const res = await fetch('/api/tasks/status');
            const data = await res.json();
            const tasks = data.active_tasks || [];

            if (tasks.length > 0) {
                const t = tasks[0];
                const actionNames = { install: '批量安装', uninstall: '批量卸载', clear: '批量清理' };
                const tName = actionNames[t.type] || '后台任务';

                if (window.currentActiveTaskId !== t.id) {
                    window.currentActiveTaskId = t.id;
                    LiquidProgress.show(`${tName}正在后台持续运行中...`);
                }

                const percent = t.total > 0 ? ((t.success + t.fail) / t.total * 100) : 0;
                let cItem = t.current_item ? String(t.current_item).split(/[\\\\/]/).pop() : '';
                LiquidProgress.update(percent, `进度: ${t.success + t.fail}/${t.total} ｜ 处理项: ${cItem}`);

            } else if (window.currentActiveTaskId) {
                // Task ends
                LiquidProgress.update(100, '所有后台列队任务全部执行闭环结束！');
                const finishedId = window.currentActiveTaskId;
                const wasRetry = window.isRetryTask;

                setTimeout(() => {
                    LiquidProgress.hide();
                    loadApps();
                    window.currentActiveTaskId = null;
                    window.isRetryTask = false;

                    if (wasRetry) {
                        showRetryReport(finishedId);
                    } else if (document.getElementById('page-title').innerText.includes('历史记录')) {
                        loadHistory(window.currentHistoryPage);
                    }
                }, 1500);
            }
        } catch (e) { }
    }, 1200);

    // 初始化页面
    renderPage('device');
});
