"""
Utilitaires de visualisation — thème sombre AXIOM
"""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots


class Visualization:
    """Visualisations thème dark industriel pour AXIOM"""

    COLORS = {
        'healthy': '#10B981',   # Emerald
        'warning': '#FBBF24',   # Amber
        'critical': '#EF4444',  # Red
        'info': '#F97316',      # Orange (primary accent)
        'secondary': '#818CF8', # Indigo
        'dark': '#0D1117',      # Dark bg
        'text': '#8B949E',      # Muted text
        'border': '#21262D',    # Dark border
    }

    TEMPLATE = 'plotly_dark'

    _LAYOUT_BASE = dict(
        paper_bgcolor='#0D1117',
        plot_bgcolor='#0D1117',
        font=dict(color='#8B949E', family='Share Tech Mono, monospace'),
        xaxis=dict(gridcolor='#21262D', zerolinecolor='#21262D'),
        yaxis=dict(gridcolor='#21262D', zerolinecolor='#21262D'),
    )
    
    @staticmethod
    def plot_sensor_data(df, sensor_columns=['température', 'vibration_x', 'vibration_y']):
        """Flux capteurs — thème sombre"""
        fig = make_subplots(
            rows=len(sensor_columns), cols=1,
            subplot_titles=sensor_columns,
            specs=[[{'secondary_y': False}] for _ in sensor_columns]
        )

        colors = [Visualization.COLORS['info'], Visualization.COLORS['warning'],
                  Visualization.COLORS['secondary']]

        def _hex_to_rgba(hex_color, alpha=0.06):
            h = hex_color.lstrip('#')
            r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
            return f'rgba({r},{g},{b},{alpha})'

        for i, sensor in enumerate(sensor_columns, 1):
            if sensor in df.columns:
                fig.add_trace(
                    go.Scatter(
                        y=df[sensor].values,
                        mode='lines',
                        name=sensor,
                        line=dict(color=colors[i-1], width=1.5),
                        fill='tozeroy',
                        fillcolor=_hex_to_rgba(colors[i-1]) if colors[i-1].startswith('#') else colors[i-1],
                    ),
                    row=i, col=1
                )

        fig.update_layout(
            height=240 * len(sensor_columns),
            template=Visualization.TEMPLATE,
            hovermode='x unified',
            showlegend=True,
            margin=dict(l=50, r=20, t=60, b=40),
            paper_bgcolor='#0D1117', plot_bgcolor='#0D1117',
            font=dict(color='#8B949E'),
        )
        fig.update_xaxes(gridcolor='#21262D', zerolinecolor='#21262D')
        fig.update_yaxes(gridcolor='#21262D', zerolinecolor='#21262D')

        return fig
    
    @staticmethod
    def plot_fft_spectrum(signal, sampling_rate=50, title='Spectre FFT'):
        """Spectre FFT — thème sombre"""
        fft = np.abs(np.fft.fft(signal))
        freq = np.fft.fftfreq(len(signal), 1/sampling_rate)
        freq = freq[:len(freq)//2]
        fft = fft[:len(fft)//2]

        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=freq, y=fft,
            mode='lines',
            name='Amplitude',
            line=dict(color=Visualization.COLORS['info'], width=1.5),
            fill='tozeroy',
            fillcolor='rgba(249,115,22,0.07)'
        ))

        fig.update_layout(
            title=dict(text=title, font=dict(size=13, color='#8B949E')),
            xaxis_title='Fréquence (Hz)',
            yaxis_title='Amplitude',
            template=Visualization.TEMPLATE,
            height=320,
            margin=dict(l=50, r=20, t=60, b=50),
            paper_bgcolor='#0D1117', plot_bgcolor='#0D1117',
            font=dict(color='#8B949E'),
            xaxis=dict(gridcolor='#21262D'), yaxis=dict(gridcolor='#21262D'),
        )
        return fig
    
    @staticmethod
    def plot_health_index_gauge(health_index, machine_id=None):
        """Gauge Health Index — thème sombre"""
        threshold_critical = 40
        threshold_warning = 70

        if health_index <= threshold_critical:
            color = Visualization.COLORS['critical']
            status = 'CRITIQUE'
        elif health_index <= threshold_warning:
            color = Visualization.COLORS['warning']
            status = 'DÉGRADÉ'
        else:
            color = Visualization.COLORS['healthy']
            status = 'NOMINAL'

        fig = go.Figure(go.Indicator(
            domain={'x': [0, 1], 'y': [0, 1]},
            value=health_index,
            mode='gauge+number+delta',
            title={'text': f"M-{machine_id:02d} — HEALTH INDEX" if machine_id else "HEALTH INDEX",
                   'font': {'size': 13, 'color': '#8B949E', 'family': 'Share Tech Mono, monospace'}},
            number={'suffix': '%', 'font': {'size': 38, 'color': color}},
            gauge={
                'axis': {'range': [0, 100], 'tickcolor': '#21262D', 'tickfont': {'color': '#8B949E'}},
                'bar': {'color': color, 'thickness': 0.65},
                'bgcolor': '#161B22',
                'bordercolor': '#21262D',
                'steps': [
                    {'range': [0, threshold_critical], 'color': 'rgba(239,68,68,0.12)'},
                    {'range': [threshold_critical, threshold_warning], 'color': 'rgba(251,191,36,0.12)'},
                    {'range': [threshold_warning, 100], 'color': 'rgba(16,185,129,0.12)'}
                ],
                'threshold': {
                    'line': {'color': '#EF4444', 'width': 3},
                    'thickness': 0.75,
                    'value': threshold_critical
                }
            }
        ))

        fig.update_layout(
            height=320,
            margin=dict(l=20, r=20, t=60, b=20),
            paper_bgcolor='#0D1117',
            font=dict(color='#8B949E'),
        )
        return fig
    
    @staticmethod
    def plot_rul_countdown(rul, machine_id=None):
        """Barre DVR restante — thème sombre"""
        fig = go.Figure()

        # Coloring by urgency
        if rul <= 30:
            bar_color = Visualization.COLORS['critical']
        elif rul <= 100:
            bar_color = Visualization.COLORS['warning']
        else:
            bar_color = Visualization.COLORS['healthy']

        fig.add_trace(go.Bar(
            x=[rul],
            y=[f"M-{machine_id:02d}" if machine_id else "DVR"],
            orientation='h',
            marker=dict(color=bar_color, line=dict(color='#21262D', width=1)),
            text=f"{rul:.0f} cycles",
            textposition='auto',
            textfont=dict(size=14, color='#0D1117', family='Share Tech Mono, monospace'),
            hovertemplate='<b>DVR</b>: %{x:.0f} cycles<extra></extra>'
        ))

        fig.update_layout(
            title=None,
            xaxis_title='Cycles restants',
            template=Visualization.TEMPLATE,
            height=220,
            margin=dict(l=80, r=20, t=30, b=40),
            showlegend=False,
            paper_bgcolor='#0D1117', plot_bgcolor='#0D1117',
            font=dict(color='#8B949E'),
            xaxis=dict(gridcolor='#21262D'), yaxis=dict(gridcolor='#21262D'),
        )
        return fig

    @staticmethod
    def plot_model_comparison(results_df):
        """Benchmark modèles — thème sombre"""
        fig = make_subplots(
            rows=1, cols=3,
            subplot_titles=('MAE Test', 'RMSE Test', 'R² Score'),
            specs=[[{'type': 'bar'}, {'type': 'bar'}, {'type': 'bar'}]]
        )

        models = results_df['Model'].values
        accent = Visualization.COLORS['info']
        c2 = Visualization.COLORS['secondary']
        c3 = Visualization.COLORS['healthy']

        fig.add_trace(
            go.Bar(x=models, y=results_df['MAE_test'].values,
                   name='MAE', marker_color=accent,
                   text=results_df['MAE_test'].values.round(2), textposition='auto'),
            row=1, col=1)
        fig.add_trace(
            go.Bar(x=models, y=results_df['RMSE_test'].values,
                   name='RMSE', marker_color=c2,
                   text=results_df['RMSE_test'].values.round(2), textposition='auto'),
            row=1, col=2)
        fig.add_trace(
            go.Bar(x=models, y=results_df['R2_test'].values,
                   name='R²', marker_color=c3,
                   text=results_df['R2_test'].values.round(4), textposition='auto'),
            row=1, col=3)

        fig.update_xaxes(tickangle=-35, gridcolor='#21262D', tickfont=dict(size=10))
        fig.update_yaxes(gridcolor='#21262D')
        fig.update_layout(
            height=380,
            template=Visualization.TEMPLATE,
            showlegend=False,
            margin=dict(l=50, r=20, t=80, b=90),
            paper_bgcolor='#0D1117', plot_bgcolor='#0D1117',
            font=dict(color='#8B949E'),
        )
        return fig
    
    @staticmethod
    def plot_confusion_matrix(y_true, y_pred, title='Matrice de Confusion'):
        """Matrice de confusion — thème sombre"""
        from sklearn.metrics import confusion_matrix
        cm = confusion_matrix(y_true, y_pred)

        fig = go.Figure(data=go.Heatmap(
            z=cm,
            x=['Prédit Sain', 'Prédit Défaillant'],
            y=['Réel Sain', 'Réel Défaillant'],
            text=cm, texttemplate='%{text}',
            textfont={"size": 16},
            colorscale=[[0, '#0D1117'], [1, '#F97316']]
        ))

        fig.update_layout(
            title=dict(text=title, font=dict(color='#8B949E')),
            height=380,
            template=Visualization.TEMPLATE,
            margin=dict(l=100, r=20, t=60, b=80),
            paper_bgcolor='#0D1117',
            font=dict(color='#8B949E'),
        )
        return fig
    
    @staticmethod
    def plot_alerts_timeline(alerts_df):
        """Timeline des alertes — thème sombre"""
        if alerts_df.empty:
            fig = go.Figure()
            fig.add_annotation(text="Aucune alerte", font=dict(color='#8B949E'))
            fig.update_layout(paper_bgcolor='#0D1117', plot_bgcolor='#0D1117')
            return fig

        color_map = {
            'INFO':     Visualization.COLORS['info'],
            'WARNING':  Visualization.COLORS['warning'],
            'CRITICAL': Visualization.COLORS['critical']
        }

        fig = go.Figure()
        for severity in ['CRITICAL', 'WARNING', 'INFO']:
            mask = alerts_df['severity'] == severity
            fig.add_trace(go.Scatter(
                x=alerts_df[mask]['timestamp'],
                y=alerts_df[mask]['machine_id'],
                mode='markers',
                name=severity,
                marker=dict(size=9, color=color_map[severity], symbol='circle'),
                text=alerts_df[mask]['message'],
                hovertemplate='<b>%{text}</b><br>Machine: %{y}<br>%{x}<extra></extra>'
            ))

        fig.update_layout(
            title=None,
            xaxis_title='Horodatage',
            yaxis_title='Machine ID',
            height=360,
            template=Visualization.TEMPLATE,
            margin=dict(l=50, r=20, t=40, b=50),
            paper_bgcolor='#0D1117', plot_bgcolor='#0D1117',
            font=dict(color='#8B949E'),
            xaxis=dict(gridcolor='#21262D'), yaxis=dict(gridcolor='#21262D'),
        )
        return fig
    
    @staticmethod
    def create_status_indicators(health_indices, ruls):
        """Crée des indicateurs de statut pour les machines"""
        status_colors = []
        status_texts = []
        
        for health, rul in zip(health_indices, ruls):
            if health <= 40 or rul <= 30:
                status_colors.append(Visualization.COLORS['critical'])
                status_texts.append(' CRITIQUE')
            elif health <= 70 or rul <= 100:
                status_colors.append(Visualization.COLORS['warning'])
                status_texts.append(' DÉGRADÉ')
            else:
                status_colors.append(Visualization.COLORS['healthy'])
                status_texts.append(' SAIN')
        
        return status_colors, status_texts
