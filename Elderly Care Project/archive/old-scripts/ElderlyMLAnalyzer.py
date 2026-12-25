"""
Complete Analysis System for Elderly Population in Thailand
รวม Machine Learning Analysis + Power BI Dataset Generation

ไฟล์นี้รวม:
1. ElderlyMLAnalyzer - สำหรับ ML Analysis
2. PowerBIDatasetGenerator - สำหรับสร้าง Dataset สำหรับ Power BI
3. Integration Functions - สำหรับรวมผลลัพธ์
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.linear_model import LinearRegression, Ridge, Lasso
from sklearn.preprocessing import StandardScaler, LabelEncoder, PolynomialFeatures
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.cluster import KMeans, DBSCAN
from sklearn.decomposition import PCA
from sklearn.pipeline import Pipeline
import joblib
from datetime import datetime
import os
import warnings
warnings.filterwarnings('ignore')

# ตั้งค่าภาษาไทย
plt.rcParams['font.family'] = ['TH Sarabun New', 'sans-serif']
sns.set_style("whitegrid")

# =============================================================================
# Machine Learning Analysis Class
# =============================================================================

class ElderlyMLAnalyzer:
    """
    คลาสสำหรับการวิเคราะห์ Machine Learning ข้อมูลผู้สูงอายุ
    """

    def __init__(self, output_folder='ML_Results'):
        self.output_folder = output_folder
        self.models = {}
        self.results = {}
        self.scalers = {}
        self.encoders = {}
        self._create_output_folder()

    def _create_output_folder(self):
        """สร้างโฟลเดอร์สำหรับผลลัพธ์"""
        if not os.path.exists(self.output_folder):
            os.makedirs(self.output_folder)
            print(f"📁 สร้างโฟลเดอร์ {self.output_folder}")

    def load_and_prepare_data(self, file_paths):
        """โหลดและเตรียมข้อมูลสำหรับ ML"""
        print("🔄 กำลังโหลดและเตรียมข้อมูล...")

        datasets = {}
        for name, path in file_paths.items():
            try:
                df = pd.read_csv(path, encoding='utf-8')
                datasets[name] = self._clean_data_for_ml(df, name)
                print(f"✅ โหลด {name}: {len(df)} rows")
            except Exception as e:
                print(f"❌ ข้อผิดพลาด {name}: {str(e)}")

        # รวมข้อมูลสำหรับ ML
        self.ml_dataset = self._create_ml_dataset(datasets)
        return datasets

    def _clean_data_for_ml(self, df, dataset_name):
        """ทำความสะอาดข้อมูลสำหรับ ML"""

        # แปลงปี
        if 'year' in df.columns:
            df['year_ad'] = df['year'] - 543

        # ทำความสะอาดข้อมูลที่เป็น null และ 0
        if 'value' in df.columns:
            df = df.dropna(subset=['value'])
            df = df[df['value'] > 0]

        # ปรับปรุงข้อมูลกลุ่มอายุ
        if 'age_group' in df.columns:
            df['age_group_clean'] = df['age_group'].apply(self._standardize_age_group)

        return df

    def _standardize_age_group(self, age_group):
        """ปรับปรุงข้อมูลกลุ่มอายุ"""
        if pd.isna(age_group):
            return 'Unknown'

        age_group = str(age_group).strip()
        mapping = {
            '60-64 ปี': '60-64', '60 - 64 ปี': '60-64',
            '65-69 ปี': '65-69', '65 -69 ปี': '65-69',
            '70-74 ปี': '70-74', '70 - 74 ปี': '70-74',
            '75 ปีขึ้นไป': '75+', '75-79 ปี': '75-79',
            'รวม': 'Total'
        }
        return mapping.get(age_group, age_group)

    def _create_ml_dataset(self, datasets):
        """สร้าง dataset รวมสำหรับ ML"""

        if 'population_by_age' not in datasets:
            raise ValueError("ต้องมีข้อมูล population_by_age")

        df = datasets['population_by_age'].copy()

        # กรองข้อมูลที่ต้องการ
        df = df[
            (df['region'] == 'ทั่วประเทศ') &
            (df['area'] == 'รวม') &
            (df['age_group_clean'] != 'Total')
        ].copy()

        return df

    def population_forecasting(self, years_ahead=10):
        """การพยากรณ์ประชากรผู้สูงอายุ"""
        print(f"\n🔮 การพยากรณ์ประชากร {years_ahead} ปีข้างหน้า")

        # เตรียมข้อมูลสำหรับ forecasting
        forecast_data = self._prepare_forecast_data()

        # ทดสอบหลายโมเดล
        models_to_test = {
            'Linear Regression': LinearRegression(),
            'Random Forest': RandomForestRegressor(n_estimators=100, random_state=42),
            'Gradient Boosting': GradientBoostingRegressor(n_estimators=100, random_state=42),
            'Ridge Regression': Ridge(alpha=1.0)
        }

        forecast_results = {}
        model_performance = {}

        for model_name, model in models_to_test.items():
            print(f"  🔄 ทดสอบ {model_name}...")

            # แบ่งข้อมูล
            X, y = forecast_data
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.2, random_state=42
            )

            # ฝึกโมเดล
            model.fit(X_train, y_train)

            # ประเมินผล
            y_pred = model.predict(X_test)
            mae = mean_absolute_error(y_test, y_pred)
            rmse = np.sqrt(mean_squared_error(y_test, y_pred))
            r2 = r2_score(y_test, y_pred)

            model_performance[model_name] = {
                'MAE': mae,
                'RMSE': rmse,
                'R²': r2
            }

            # พยากรณ์อนาคต
            future_predictions = self._predict_future(model, X, years_ahead)
            forecast_results[model_name] = future_predictions

            print(f"    MAE: {mae:,.0f}, RMSE: {rmse:,.0f}, R²: {r2:.3f}")

        # เลือกโมเดลที่ดีที่สุด
        best_model_name = min(model_performance.keys(),
                             key=lambda x: model_performance[x]['RMSE'])

        print(f"\n🏆 โมเดลที่ดีที่สุด: {best_model_name}")

        # บันทึกผลลัพธ์
        self.models['forecasting'] = models_to_test[best_model_name]
        self.results['forecast_performance'] = model_performance
        self.results['forecast_predictions'] = forecast_results[best_model_name]

        return forecast_results, model_performance

    def _prepare_forecast_data(self):
        """เตรียมข้อมูลสำหรับ forecasting"""

        df = self.ml_dataset.copy()

        # สร้าง features
        le_sex = LabelEncoder()
        le_age = LabelEncoder()

        df['sex_encoded'] = le_sex.fit_transform(df['sex'])
        df['age_encoded'] = le_age.fit_transform(df['age_group_clean'])

        # เก็บ encoders
        self.encoders['sex'] = le_sex
        self.encoders['age'] = le_age

        # สร้าง polynomial features
        df['year_squared'] = df['year_ad'] ** 2
        df['year_cubed'] = df['year_ad'] ** 3

        # Interaction features
        df['year_sex'] = df['year_ad'] * df['sex_encoded']
        df['year_age'] = df['year_ad'] * df['age_encoded']

        # เลือก features
        features = ['year_ad', 'year_squared', 'year_cubed',
                   'sex_encoded', 'age_encoded', 'year_sex', 'year_age']

        X = df[features]
        y = df['value']

        return X, y

    def _predict_future(self, model, X_historical, years_ahead):
        """พยากรณ์อนาคต"""

        current_year = X_historical['year_ad'].max()
        future_years = range(current_year + 1, current_year + years_ahead + 1)

        predictions = []

        # สร้างข้อมูลสำหรับพยากรณ์
        for year in future_years:
            for sex_encoded in X_historical['sex_encoded'].unique():
                for age_encoded in X_historical['age_encoded'].unique():

                    future_features = {
                        'year_ad': year,
                        'year_squared': year ** 2,
                        'year_cubed': year ** 3,
                        'sex_encoded': sex_encoded,
                        'age_encoded': age_encoded,
                        'year_sex': year * sex_encoded,
                        'year_age': year * age_encoded
                    }

                    X_future = pd.DataFrame([future_features])
                    pred = model.predict(X_future)[0]

                    predictions.append({
                        'year': year,
                        'sex': self.encoders['sex'].inverse_transform([sex_encoded])[0],
                        'age_group': self.encoders['age'].inverse_transform([age_encoded])[0],
                        'predicted_population': max(0, pred)  # ป้องกันค่าลบ
                    })

        return pd.DataFrame(predictions)

    def demographic_clustering(self):
        """การจัดกลุ่มทางประชากรศาสตร์"""
        print("\n🔍 การวิเคราะห์ Clustering")

        # เตรียมข้อมูลสำหรับ clustering
        cluster_data = self._prepare_cluster_data()

        # ทดสอบจำนวน cluster ที่เหมาะสม
        optimal_clusters = self._find_optimal_clusters(cluster_data)

        # K-Means Clustering
        kmeans_results = self._perform_kmeans(cluster_data, optimal_clusters)

        # DBSCAN Clustering
        dbscan_results = self._perform_dbscan(cluster_data)

        # Principal Component Analysis
        pca_results = self._perform_pca(cluster_data)

        # บันทึกผลลัพธ์
        self.results['clustering'] = {
            'kmeans': kmeans_results,
            'dbscan': dbscan_results,
            'pca': pca_results,
            'optimal_clusters': optimal_clusters
        }

        return self.results['clustering']

    def _prepare_cluster_data(self):
        """เตรียมข้อมูลสำหรับ clustering"""

        # รวบรวมข้อมูลตามภูมิภาคและปี
        df = self.ml_dataset.copy()

        # กรองเฉพาะข้อมูลที่ต้องการ
        df = df[df['sex'] == 'รวม'].copy()

        # สร้าง pivot table
        pivot_data = df.pivot_table(
            index='region',
            columns=['year_ad', 'age_group_clean'],
            values='value',
            fill_value=0
        )

        # คำนวณสถิติเพิ่มเติม
        features_df = pd.DataFrame(index=pivot_data.index)

        # Total population by region
        features_df['total_population'] = pivot_data.sum(axis=1)

        # Growth rate calculation
        years = sorted(df['year_ad'].unique())
        if len(years) > 1:
            for i in range(1, len(years)):
                current_year = years[i]
                prev_year = years[i-1]

                current_cols = [col for col in pivot_data.columns if col[0] == current_year]
                prev_cols = [col for col in pivot_data.columns if col[0] == prev_year]

                if current_cols and prev_cols:
                    current_total = pivot_data[current_cols].sum(axis=1)
                    prev_total = pivot_data[prev_cols].sum(axis=1)

                    growth_rate = ((current_total - prev_total) / prev_total * 100).fillna(0)
                    features_df[f'growth_rate_{prev_year}_{current_year}'] = growth_rate

        # ลบข้อมูลที่เป็น inf หรือ NaN
        features_df = features_df.replace([np.inf, -np.inf], np.nan).fillna(0)

        return features_df

    def _find_optimal_clusters(self, data):
        """หาจำนวน cluster ที่เหมาะสม"""

        # Standardize data
        scaler = StandardScaler()
        data_scaled = scaler.fit_transform(data)

        # Elbow method
        inertias = []
        K_range = range(2, min(10, len(data)))

        for k in K_range:
            kmeans = KMeans(n_clusters=k, random_state=42)
            kmeans.fit(data_scaled)
            inertias.append(kmeans.inertia_)

        # หาจุด elbow
        differences = np.diff(inertias)
        second_differences = np.diff(differences)
        optimal_k = K_range[np.argmax(second_differences) + 1]

        return optimal_k

    def _perform_kmeans(self, data, n_clusters):
        """ทำ K-Means clustering"""

        # Standardize data
        scaler = StandardScaler()
        data_scaled = scaler.fit_transform(data)
        self.scalers['clustering'] = scaler

        # K-Means
        kmeans = KMeans(n_clusters=n_clusters, random_state=42)
        clusters = kmeans.fit_predict(data_scaled)

        # สร้างผลลัพธ์
        results_df = data.copy()
        results_df['cluster'] = clusters

        # วิเคราะห์ clusters
        cluster_analysis = []
        for cluster_id in range(n_clusters):
            cluster_data = results_df[results_df['cluster'] == cluster_id]

            analysis = {
                'cluster_id': cluster_id,
                'size': len(cluster_data),
                'regions': cluster_data.index.tolist(),
                'avg_total_population': cluster_data['total_population'].mean(),
                'characteristics': self._analyze_cluster_characteristics(cluster_data)
            }
            cluster_analysis.append(analysis)

        return {
            'cluster_assignments': results_df,
            'cluster_analysis': cluster_analysis,
            'model': kmeans
        }

    def _perform_dbscan(self, data):
        """ทำ DBSCAN clustering"""

        # Standardize data
        scaler = StandardScaler()
        data_scaled = scaler.fit_transform(data)

        # DBSCAN
        dbscan = DBSCAN(eps=0.5, min_samples=2)
        clusters = dbscan.fit_predict(data_scaled)

        # สร้างผลลัพธ์
        results_df = data.copy()
        results_df['cluster'] = clusters

        # นับจำนวน clusters (ไม่รวม noise points = -1)
        n_clusters = len(set(clusters)) - (1 if -1 in clusters else 0)
        n_noise = list(clusters).count(-1)

        return {
            'cluster_assignments': results_df,
            'n_clusters': n_clusters,
            'n_noise': n_noise,
            'model': dbscan
        }

    def _perform_pca(self, data):
        """ทำ Principal Component Analysis"""

        # Standardize data
        scaler = StandardScaler()
        data_scaled = scaler.fit_transform(data)

        # PCA
        pca = PCA()
        pca_result = pca.fit_transform(data_scaled)

        # สร้าง DataFrame สำหรับผลลัพธ์
        pca_df = pd.DataFrame(
            pca_result[:, :3],  # เอาแค่ 3 components แรก
            columns=['PC1', 'PC2', 'PC3'],
            index=data.index
        )

        # วิเคราะห์ความสำคัญของ components
        explained_variance = pca.explained_variance_ratio_
        cumulative_variance = np.cumsum(explained_variance)

        return {
            'pca_coordinates': pca_df,
            'explained_variance': explained_variance,
            'cumulative_variance': cumulative_variance,
            'feature_importance': pca.components_,
            'model': pca
        }

    def _analyze_cluster_characteristics(self, cluster_data):
        """วิเคราะห์ลักษณะของ cluster"""

        characteristics = {}

        # หาค่าเฉลี่ยของแต่ละ feature
        numeric_cols = cluster_data.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            if col != 'cluster':
                characteristics[col] = {
                    'mean': cluster_data[col].mean(),
                    'std': cluster_data[col].std()
                }

        return characteristics

    def trend_analysis(self):
        """การวิเคราะห์แนวโน้ม"""
        print("\n📈 การวิเคราะห์แนวโน้ม")

        # Time series decomposition
        trend_data = self._prepare_trend_data()

        # Trend detection
        trend_analysis = self._detect_trends(trend_data)

        # Change point detection
        change_points = self._detect_change_points(trend_data)

        # บันทึกผลลัพธ์
        self.results['trend_analysis'] = {
            'trend_detection': trend_analysis,
            'change_points': change_points
        }

        return self.results['trend_analysis']

    def _prepare_trend_data(self):
        """เตรียมข้อมูลสำหรับ trend analysis"""

        df = self.ml_dataset.copy()

        # รวมข้อมูลตามปีและเพศ
        trend_data = df[df['age_group_clean'] == 'Total'].groupby(['year_ad', 'sex'])['value'].sum().reset_index()

        return trend_data

    def _detect_trends(self, data):
        """ตรวจจับแนวโน้ม"""

        trends = {}

        for sex in data['sex'].unique():
            sex_data = data[data['sex'] == sex].copy()
            sex_data = sex_data.sort_values('year_ad')

            # Linear regression สำหรับหา trend
            X = sex_data['year_ad'].values.reshape(-1, 1)
            y = sex_data['value'].values

            lr = LinearRegression()
            lr.fit(X, y)

            # คำนวณ trend metrics
            slope = lr.coef_[0]
            r_squared = lr.score(X, y)

            # ประเมิน trend direction
            if slope > 0:
                trend_direction = 'เพิ่มขึ้น'
            elif slope < 0:
                trend_direction = 'ลดลง'
            else:
                trend_direction = 'คงที่'

            trends[sex] = {
                'slope': slope,
                'r_squared': r_squared,
                'direction': trend_direction,
                'strength': 'แข็งแกร่ง' if r_squared > 0.8 else 'ปานกลาง' if r_squared > 0.5 else 'อ่อน'
            }

        return trends

    def _detect_change_points(self, data):
        """ตรวจจับจุดเปลี่ยนแปลงสำคัญ"""

        change_points = {}

        for sex in data['sex'].unique():
            sex_data = data[data['sex'] == sex].copy()
            sex_data = sex_data.sort_values('year_ad')

            values = sex_data['value'].values
            years = sex_data['year_ad'].values

            # หาจุดที่มีการเปลี่ยนแปลงมากที่สุด
            if len(values) > 2:
                differences = np.diff(values)
                max_change_idx = np.argmax(np.abs(differences))

                change_points[sex] = {
                    'year': years[max_change_idx + 1],
                    'change': differences[max_change_idx],
                    'percentage_change': (differences[max_change_idx] / values[max_change_idx]) * 100
                }

        return change_points

    def generate_insights_report(self):
        """สร้างรายงาน Insights จาก ML Analysis"""
        print("\n📋 สร้างรายงาน ML Insights")

        insights = {
            'forecast_insights': self._generate_forecast_insights(),
            'clustering_insights': self._generate_clustering_insights(),
            'trend_insights': self._generate_trend_insights(),
            'recommendations': self._generate_recommendations()
        }

        # สร้างรายงาน HTML
        report_html = self._create_html_report(insights)

        # บันทึกไฟล์
        report_path = f"{self.output_folder}/ML_Analysis_Report.html"
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(report_html)

        print(f"✅ บันทึกรายงาน: {report_path}")

        return insights

    def _generate_forecast_insights(self):
        """สร้าง insights จากการพยากรณ์"""

        if 'forecast_predictions' not in self.results:
            return "ไม่มีข้อมูลการพยากรณ์"

        predictions = self.results['forecast_predictions']

        # วิเคราะห์การเพิ่มขึ้นใน 5 ปีข้างหน้า
        next_5_years = predictions[predictions['year'] <= predictions['year'].min() + 4]
        total_predicted = next_5_years.groupby('year')['predicted_population'].sum()

        current_total = self.ml_dataset[self.ml_dataset['sex'] == 'รวม']['value'].sum()
        predicted_2025 = total_predicted.iloc[0] if len(total_predicted) > 0 else 0

        growth_rate = ((predicted_2025 - current_total) / current_total * 100) if current_total > 0 else 0

        insights = {
            'current_population': current_total,
            'predicted_2025': predicted_2025,
            'expected_growth_rate': growth_rate,
            'key_findings': [
                f"คาดว่าในปี 2025 จะมีผู้สูงอายุ {predicted_2025:,.0f} คน",
                f"อัตราการเพิ่มขึ้น {growth_rate:.1f}% จากปัจจุบัน",
                "แนวโน้มการเพิ่มขึ้นอย่างต่อเนื่อง" if growth_rate > 0 else "แนวโน้มคงที่หรือลดลง"
            ]
        }

        return insights

    def _generate_clustering_insights(self):
        """สร้าง insights จากการจัดกลุ่ม"""

        if 'clustering' not in self.results:
            return "ไม่มีข้อมูลการจัดกลุ่ม"

        kmeans_results = self.results['clustering']['kmeans']
        cluster_analysis = kmeans_results['cluster_analysis']

        insights = {
            'n_clusters': len(cluster_analysis),
            'cluster_characteristics': [],
            'key_findings': []
        }

        for cluster in cluster_analysis:
            characteristics = {
                'cluster_id': cluster['cluster_id'],
                'regions': cluster['regions'],
                'avg_population': cluster['avg_total_population'],
                'description': self._describe_cluster(cluster)
            }
            insights['cluster_characteristics'].append(characteristics)

        insights['key_findings'] = [
            f"พบ {len(cluster_analysis)} กลุ่มภูมิภาคที่มีลักษณะคล้ายกัน",
            "การจัดกลุ่มช่วยในการวางแผนนโยบายเฉพาะภูมิภาค",
            "ภูมิภาคในกลุ่มเดียวกันควรใช้ยุทธศาสตร์คล้ายกัน"
        ]

        return insights

    def _generate_trend_insights(self):
        """สร้าง insights จากการวิเคราะห์แนวโน้ม"""

        if 'trend_analysis' not in self.results:
            return "ไม่มีข้อมูลการวิเคราะห์แนวโน้ม"

        trend_detection = self.results['trend_analysis']['trend_detection']
        change_points = self.results['trend_analysis']['change_points']

        insights = {
            'trend_summary': {},
            'change_points': change_points,
            'key_findings': []
        }

        for sex, trend_data in trend_detection.items():
            insights['trend_summary'][sex] = {
                'direction': trend_data['direction'],
                'strength': trend_data['strength'],
                'slope': trend_data['slope'],
                'r_squared': trend_data['r_squared']
            }

        # สร้าง key findings
        total_trend = trend_detection.get('รวม', {})
        if total_trend:
            insights['key_findings'].append(
                f"แนวโน้มรวม: {total_trend['direction']} ({total_trend['strength']})"
            )

        return insights

    def _generate_recommendations(self):
        """สร้างข้อเสนอแนะจากการวิเคราะห์ ML"""

        recommendations = {
            'policy_recommendations': [
                "เตรียมระบบสุขภาพรองรับผู้สูงอายุที่เพิ่มขึ้น",
                "พัฒนาระบบการดูแลระยะยาวในชุมชน",
                "ส่งเสริมการจ้างงานผู้สูงอายุที่มีศักยภาพ",
                "ปรับปรุงโครงสร้างพื้นฐานให้เหมาะกับผู้สูงอายุ"
            ],
            'data_recommendations': [
                "รวบรวมข้อมูลเพิ่มเติมระดับจังหวัด",
                "เพิ่มความถี่ในการเก็บข้อมูล (รายปี)",
                "เก็บข้อมูลสุขภาพและความต้องการของผู้สูงอายุ",
                "พัฒนาระบบ Real-time monitoring"
            ],
            'research_recommendations': [
                "ศึกษาผลกระทบทางเศรษฐกิจ",
                "วิจัยรูปแบบการดูแลที่เหมาะสม",
                "พัฒนา AI สำหรับการพยากรณ์ที่แม่นยำขึ้น",
                "ศึกษาเปรียบเทียบกับประเทศอื่น"
            ]
        }

        return recommendations

    def _describe_cluster(self, cluster_info):
        """อธิบายลักษณะของ cluster"""

        avg_pop = cluster_info['avg_total_population']
        regions = cluster_info['regions']

        if avg_pop > 1000000:
            pop_level = "ประชากรสูงอายุสูง"
        elif avg_pop > 500000:
            pop_level = "ประชากรสูงอายุปานกลาง"
        else:
            pop_level = "ประชากรสูงอายุต่ำ"

        description = f"{pop_level} - รวม {len(regions)} ภูมิภาค"

        return description

    def _create_html_report(self, insights):
        """สร้างรายงาน HTML"""

        html_template = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>รายงาน Machine Learning Analysis - ผู้สูงอายุไทย</title>
            <meta charset="utf-8">
            <style>
                body {{ font-family: 'TH Sarabun New', Arial, sans-serif; margin: 40px; }}
                .header {{ background: #34495e; color: white; padding: 20px; text-align: center; }}
                .section {{ margin: 30px 0; padding: 20px; border-left: 4px solid #3498db; }}
                .insight-box {{ background: #ecf0f1; padding: 15px; margin: 10px 0; border-radius: 8px; }}
                .metric {{ display: inline-block; margin: 10px; padding: 15px; 
                          background: #2c3e50; color: white; border-radius: 8px; text-align: center; }}
                .number {{ font-size: 1.5em; font-weight: bold; }}
                ul {{ list-style-type: none; }}
                li {{ margin: 8px 0; padding-left: 20px; }}
                li:before {{ content: "🔍"; margin-right: 10px; }}
                .recommendation {{ background: #e8f5e8; border-left: 4px solid #27ae60; }}
                .forecast {{ background: #e8f4f8; border-left: 4px solid #3498db; }}
                .clustering {{ background: #fdf2e9; border-left: 4px solid #f39c12; }}
                .trend {{ background: #fdeaea; border-left: 4px solid #e74c3c; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>🤖 Machine Learning Analysis</h1>
                <p>การวิเคราะห์ผู้สูงอายุประเทศไทยด้วย AI</p>
            </div>
            
            <div class="section forecast">
                <h2>🔮 การพยากรณ์ประชากร</h2>
                <div class="insight-box">
                    <h3>ผลการพยากรณ์</h3>
                    <div class="metric">
                        <div class="number">{insights['forecast_insights'].get('predicted_2025', 0):,.0f}</div>
                        <div>คาดการณ์ปี 2025</div>
                    </div>
                    <div class="metric">
                        <div class="number">{insights['forecast_insights'].get('expected_growth_rate', 0):.1f}%</div>
                        <div>อัตราการเพิ่มขึ้น</div>
                    </div>
                </div>
                <ul>
                    {self._format_list_items(insights['forecast_insights'].get('key_findings', []))}
                </ul>
            </div>
            
            <div class="section clustering">
                <h2>🔍 การจัดกลุ่มภูมิภาค</h2>
                <div class="insight-box">
                    <h3>ผลการจัดกลุ่ม</h3>
                    <p>พบ {insights['clustering_insights'].get('n_clusters', 0)} กลุ่มภูมิภาคที่มีลักษณะคล้ายกัน</p>
                </div>
                <ul>
                    {self._format_list_items(insights['clustering_insights'].get('key_findings', []))}
                </ul>
            </div>
            
            <div class="section trend">
                <h2>📈 การวิเคราะห์แนวโน้ม</h2>
                <div class="insight-box">
                    <h3>แนวโน้มหลัก</h3>
                    {self._format_trend_summary(insights['trend_insights'])}
                </div>
                <ul>
                    {self._format_list_items(insights['trend_insights'].get('key_findings', []))}
                </ul>
            </div>
            
            <div class="section recommendation">
                <h2>💡 ข้อเสนอแนะ</h2>
                
                <div class="insight-box">
                    <h3>📋 นโยบายภาครัฐ</h3>
                    <ul>
                        {self._format_list_items(insights['recommendations']['policy_recommendations'])}
                    </ul>
                </div>
                
                <div class="insight-box">
                    <h3>📊 การพัฒนาข้อมูล</h3>
                    <ul>
                        {self._format_list_items(insights['recommendations']['data_recommendations'])}
                    </ul>
                </div>
                
                <div class="insight-box">
                    <h3>🔬 การวิจัยเพิ่มเติม</h3>
                    <ul>
                        {self._format_list_items(insights['recommendations']['research_recommendations'])}
                    </ul>
                </div>
            </div>
            
            <div style="text-align: center; margin-top: 40px; color: #7f8c8d;">
                <p>รายงานสร้างโดย AI Analysis System | {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            </div>
        </body>
        </html>
        """

        return html_template

    def _format_list_items(self, items):
        """จัดรูปแบบ list items สำหรับ HTML"""
        return '\n'.join([f'<li>{item}</li>' for item in items])

    def _format_trend_summary(self, trend_insights):
        """จัดรูปแบบสรุปแนวโน้มสำหรับ HTML"""

        if not isinstance(trend_insights, dict) or 'trend_summary' not in trend_insights:
            return "<p>ไม่มีข้อมูลแนวโน้ม</p>"

        summary_html = ""
        for sex, data in trend_insights['trend_summary'].items():
            summary_html += f"<p><strong>{sex}:</strong> {data['direction']} ({data['strength']})</p>"

        return summary_html

    def export_ml_results(self):
        """Export ผลลัพธ์ ML เป็นไฟล์"""

        print("\n💾 Export ผลลัพธ์ ML Analysis")

        # 1. Export การพยากรณ์
        if 'forecast_predictions' in self.results:
            predictions_df = self.results['forecast_predictions']
            predictions_df.to_csv(f'{self.output_folder}/ML_Predictions.csv',
                                 index=False, encoding='utf-8-sig')
            print("✅ Export การพยากรณ์: ML_Predictions.csv")

        # 2. Export ผล clustering
        if 'clustering' in self.results:
            cluster_df = self.results['clustering']['kmeans']['cluster_assignments']
            cluster_df.to_csv(f'{self.output_folder}/ML_Clustering.csv',
                             index=True, encoding='utf-8-sig')
            print("✅ Export การจัดกลุ่ม: ML_Clustering.csv")

        # 3. Export model performance
        performance_data = []
        if 'forecast_performance' in self.results:
            for model_name, metrics in self.results['forecast_performance'].items():
                performance_data.append({
                    'Model': model_name,
                    'MAE': metrics['MAE'],
                    'RMSE': metrics['RMSE'],
                    'R_squared': metrics['R²']
                })

        if performance_data:
            performance_df = pd.DataFrame(performance_data)
            performance_df.to_csv(f'{self.output_folder}/ML_Model_Performance.csv',
                                 index=False, encoding='utf-8-sig')
            print("✅ Export ประสิทธิภาพโมเดล: ML_Model_Performance.csv")

        # 4. บันทึกโมเดลที่ดีที่สุด
        if 'forecasting' in self.models:
            joblib.dump(self.models['forecasting'],
                       f'{self.output_folder}/best_forecast_model.pkl')
            print("✅ บันทึกโมเดล: best_forecast_model.pkl")


# =============================================================================
# Power BI Dataset Generator Class
# =============================================================================

class PowerBIDatasetGenerator:
    """
    คลาสสำหรับสร้าง Dataset ที่เหมาะสมกับ Power BI
    """

    def __init__(self, output_folder='PowerBI_Datasets'):
        self.output_folder = output_folder
        self.create_output_folder()

    def create_output_folder(self):
        """สร้างโฟลเดอร์สำหรับเก็บไฟล์"""
        if not os.path.exists(self.output_folder):
            os.makedirs(self.output_folder)
            print(f"📁 สร้างโฟลเดอร์ {self.output_folder}")

    def load_and_clean_data(self, file_paths):
        """โหลดและทำความสะอาดข้อมูลจากไฟล์ CSV"""
        datasets = {}

        for dataset_name, file_path in file_paths.items():
            try:
                # อ่านข้อมูล
                df = pd.read_csv(file_path, encoding='utf-8')

                # ทำความสะอาดพื้นฐาน
                df = self._clean_basic_data(df, dataset_name)

                datasets[dataset_name] = df
                print(f"✅ โหลดข้อมูล {dataset_name}: {len(df)} rows")

            except Exception as e:
                print(f"❌ ข้อผิดพลาด {dataset_name}: {str(e)}")

        return datasets

    def _clean_basic_data(self, df, dataset_name):
        """ทำความสะอาดข้อมูลพื้นฐาน"""

        # แปลงปี พ.ศ. เป็น ค.ศ.
        if 'year' in df.columns:
            df['Year_AD'] = df['year'] - 543
            df['Year_BE'] = df['year']

        # สร้างคอลัมน์ Date สำหรับ Power BI
        if 'Year_AD' in df.columns:
            df['Date'] = pd.to_datetime(df['Year_AD'].astype(str) + '-01-01')

        # ทำความสะอาดข้อมูลที่เป็น null
        if 'value' in df.columns:
            df = df.dropna(subset=['value'])
            df = df[df['value'] > 0]  # กรองค่าที่เป็น 0 หรือติดลบ

        # ปรับปรุงข้อมูลกลุ่มอายุ
        if 'age_group' in df.columns:
            df['Age_Group_Clean'] = df['age_group'].apply(self._standardize_age_group)
            df['Age_Group_Order'] = df['Age_Group_Clean'].apply(self._get_age_order)

        # ปรับปรุงข้อมูลภูมิภาค
        if 'region' in df.columns:
            df['Region_Clean'] = df['region'].apply(self._standardize_region)

        # ปรับปรุงข้อมูลเพศ
        if 'sex' in df.columns:
            df['Gender'] = df['sex'].replace({'ชาย': 'Male', 'หญิง': 'Female', 'รวม': 'Total'})

        # ปรับปรุงข้อมูลพื้นที่
        if 'area' in df.columns:
            df['Area_Type'] = df['area'].replace({
                'รวม': 'Total',
                'ในเขตเทศบาล': 'Municipal',
                'นอกเขตเทศบาล': 'Non-Municipal'
            })

        return df

    def _standardize_age_group(self, age_group):
        """ปรับปรุงข้อมูลกลุ่มอายุให้เป็นมาตรฐาน"""
        if pd.isna(age_group):
            return 'Unknown'

        age_group = str(age_group).strip()

        # Mapping กลุ่มอายุ
        age_mapping = {
            '60-64 ปี': '60-64',
            '60 - 64 ปี': '60-64',
            '65-69 ปี': '65-69',
            '65 -69 ปี': '65-69',
            '70-74 ปี': '70-74',
            '70 - 74 ปี': '70-74',
            '75 ปีขึ้นไป': '75+',
            '75-79 ปี': '75-79',
            '75 - 79 ปี': '75-79',
            '80 ปีขึ้นไป': '80+',
            'รวม': 'Total'
        }

        return age_mapping.get(age_group, age_group)

    def _get_age_order(self, age_group):
        """สร้างลำดับสำหรับการเรียงลำดับกลุ่มอายุ"""
        order_mapping = {
            '60-64': 1,
            '65-69': 2,
            '70-74': 3,
            '75-79': 4,
            '75+': 5,
            '80+': 6,
            'Total': 999
        }
        return order_mapping.get(age_group, 100)

    def _standardize_region(self, region):
        """ปรับปรุงข้อมูลภูมิภาค"""
        if pd.isna(region):
            return 'Unknown'

        region_mapping = {
            'ทั่วประเทศ': 'National',
            'กรุงเทพมหานคร': 'Bangkok',
            'ภาคกลาง': 'Central',
            'ภาคกลาง(ไม่รวมกรุงเทพมหานคร)': 'Central (Excl. Bangkok)',
            'ภาคเหนือ': 'Northern',
            'ภาคตะวันออกเฉียงเหนือ': 'Northeastern',
            'ภาคใต้': 'Southern'
        }

        return region_mapping.get(region, region)

    def create_fact_tables(self, datasets):
        """สร้าง Fact Tables สำหรับ Power BI"""
        fact_tables = {}

        # 1. Fact Table หลัก - ประชากรผู้สูงอายุ
        if 'population_by_age' in datasets:
            fact_tables['Fact_Elderly_Population'] = self._create_main_fact_table(datasets['population_by_age'])

        # 2. Fact Table - ประเภทผู้สูงอายุ
        if 'elderly_types' in datasets:
            fact_tables['Fact_Elderly_Types'] = self._create_elderly_types_fact(datasets['elderly_types'])

        # 3. Fact Table - การอยู่อาศัย
        if 'living_arrangement' in datasets:
            fact_tables['Fact_Living_Arrangement'] = self._create_living_fact(datasets['living_arrangement'])

        # 4. Fact Table - ประเภทที่อยู่อาศัย
        if 'housing_type' in datasets:
            fact_tables['Fact_Housing_Type'] = self._create_housing_fact(datasets['housing_type'])

        return fact_tables

    def _create_main_fact_table(self, df):
        """สร้าง Fact Table หลัก"""
        fact_df = df[[
            'Date', 'Year_AD', 'Year_BE',
            'Region_Clean', 'Area_Type', 'Age_Group_Clean', 'Age_Group_Order',
            'Gender', 'value'
        ]].copy()

        # เปลี่ยนชื่อคอลัมน์
        fact_df.columns = [
            'Date', 'Year_AD', 'Year_BE',
            'Region', 'Area_Type', 'Age_Group', 'Age_Group_Order',
            'Gender', 'Population'
        ]

        # เพิ่ม ID
        fact_df['Population_ID'] = range(1, len(fact_df) + 1)

        # เรียงลำดับคอลัมน์
        fact_df = fact_df[[
            'Population_ID', 'Date', 'Year_AD', 'Year_BE',
            'Region', 'Area_Type', 'Age_Group', 'Age_Group_Order',
            'Gender', 'Population'
        ]]

        return fact_df

    def _create_elderly_types_fact(self, df):
        """สร้าง Fact Table ประเภทผู้สูงอายุ"""
        fact_df = df[[
            'Date', 'Year_AD', 'Year_BE',
            'Gender', 'Age_Group_Clean', 'type_older_persons', 'value'
        ]].copy()

        fact_df.columns = [
            'Date', 'Year_AD', 'Year_BE',
            'Gender', 'Age_Group', 'Elderly_Type', 'Population'
        ]

        fact_df['Elderly_Type_ID'] = range(1, len(fact_df) + 1)

        return fact_df[[
            'Elderly_Type_ID', 'Date', 'Year_AD', 'Year_BE',
            'Gender', 'Age_Group', 'Elderly_Type', 'Population'
        ]]

    def _create_living_fact(self, df):
        """สร้าง Fact Table การอยู่อาศัย"""
        fact_df = df[[
            'Date', 'Year_AD', 'Year_BE',
            'Region_Clean', 'person_res_eld', 'value'
        ]].copy()

        fact_df.columns = [
            'Date', 'Year_AD', 'Year_BE',
            'Region', 'Living_With', 'Population'
        ]

        fact_df['Living_ID'] = range(1, len(fact_df) + 1)

        return fact_df[[
            'Living_ID', 'Date', 'Year_AD', 'Year_BE',
            'Region', 'Living_With', 'Population'
        ]]

    def _create_housing_fact(self, df):
        """สร้าง Fact Table ประเภทที่อยู่อาศัย"""
        fact_df = df[[
            'Date', 'Year_AD', 'Year_BE',
            'Region_Clean', 'Area_Type', 'type_of_con_mat', 'value'
        ]].copy()

        fact_df.columns = [
            'Date', 'Year_AD', 'Year_BE',
            'Region', 'Area_Type', 'Housing_Material', 'Population'
        ]

        fact_df['Housing_ID'] = range(1, len(fact_df) + 1)

        return fact_df[[
            'Housing_ID', 'Date', 'Year_AD', 'Year_BE',
            'Region', 'Area_Type', 'Housing_Material', 'Population'
        ]]

    def create_dimension_tables(self, datasets):
        """สร้าง Dimension Tables สำหรับ Power BI"""
        dimensions = {}

        # 1. Dimension - เวลา (Date)
        dimensions['Dim_Date'] = self._create_date_dimension(datasets)

        # 2. Dimension - ภูมิภาค
        dimensions['Dim_Region'] = self._create_region_dimension(datasets)

        # 3. Dimension - กลุ่มอายุ
        dimensions['Dim_Age_Group'] = self._create_age_dimension(datasets)

        # 4. Dimension - เพศ
        dimensions['Dim_Gender'] = self._create_gender_dimension()

        # 5. Dimension - ประเภทพื้นที่
        dimensions['Dim_Area_Type'] = self._create_area_dimension()

        # 6. Dimension - ประเภทผู้สูงอายุ
        if 'elderly_types' in datasets:
            dimensions['Dim_Elderly_Type'] = self._create_elderly_type_dimension(datasets['elderly_types'])

        return dimensions

    def _create_date_dimension(self, datasets):
        """สร้าง Date Dimension"""
        # รวบรวมปีทั้งหมด
        all_years = set()
        for df in datasets.values():
            if 'Year_AD' in df.columns:
                all_years.update(df['Year_AD'].unique())

        date_data = []
        for year in sorted(all_years):
            date_data.append({
                'Date': pd.to_datetime(f'{year}-01-01'),
                'Year_AD': year,
                'Year_BE': year + 543,
                'Year_Thai': f'พ.ศ. {year + 543}',
                'Year_Western': f'ค.ศ. {year}',
                'Decade': f'{(year // 10) * 10}s',
                'Is_Current_Decade': year >= 2010
            })

        return pd.DataFrame(date_data)

    def _create_region_dimension(self, datasets):
        """สร้าง Region Dimension"""
        regions = set()
        for df in datasets.values():
            if 'Region_Clean' in df.columns:
                regions.update(df['Region_Clean'].unique())

        region_data = []
        region_info = {
            'National': {'Thai_Name': 'ทั่วประเทศ', 'Region_Type': 'National', 'Sort_Order': 1},
            'Bangkok': {'Thai_Name': 'กรุงเทพมหานคร', 'Region_Type': 'Capital', 'Sort_Order': 2},
            'Central': {'Thai_Name': 'ภาคกลาง', 'Region_Type': 'Region', 'Sort_Order': 3},
            'Central (Excl. Bangkok)': {'Thai_Name': 'ภาคกลาง(ไม่รวมกรุงเทพฯ)', 'Region_Type': 'Region', 'Sort_Order': 4},
            'Northern': {'Thai_Name': 'ภาคเหนือ', 'Region_Type': 'Region', 'Sort_Order': 5},
            'Northeastern': {'Thai_Name': 'ภาคตะวันออกเฉียงเหนือ', 'Region_Type': 'Region', 'Sort_Order': 6},
            'Southern': {'Thai_Name': 'ภาคใต้', 'Region_Type': 'Region', 'Sort_Order': 7}
        }

        for region in sorted(regions):
            info = region_info.get(region, {
                'Thai_Name': region,
                'Region_Type': 'Other',
                'Sort_Order': 99
            })

            region_data.append({
                'Region_ID': len(region_data) + 1,
                'Region': region,
                'Region_Thai': info['Thai_Name'],
                'Region_Type': info['Region_Type'],
                'Sort_Order': info['Sort_Order']
            })

        return pd.DataFrame(region_data)

    def _create_age_dimension(self, datasets):
        """สร้าง Age Group Dimension"""
        age_groups = set()
        for df in datasets.values():
            if 'Age_Group_Clean' in df.columns:
                age_groups.update(df['Age_Group_Clean'].unique())

        age_data = []
        age_info = {
            '60-64': {'Thai_Name': '60-64 ปี', 'Min_Age': 60, 'Max_Age': 64, 'Is_Total': False},
            '65-69': {'Thai_Name': '65-69 ปี', 'Min_Age': 65, 'Max_Age': 69, 'Is_Total': False},
            '70-74': {'Thai_Name': '70-74 ปี', 'Min_Age': 70, 'Max_Age': 74, 'Is_Total': False},
            '75-79': {'Thai_Name': '75-79 ปี', 'Min_Age': 75, 'Max_Age': 79, 'Is_Total': False},
            '75+': {'Thai_Name': '75 ปีขึ้นไป', 'Min_Age': 75, 'Max_Age': 120, 'Is_Total': False},
            '80+': {'Thai_Name': '80 ปีขึ้นไป', 'Min_Age': 80, 'Max_Age': 120, 'Is_Total': False},
            'Total': {'Thai_Name': 'รวมทั้งหมด', 'Min_Age': 60, 'Max_Age': 120, 'Is_Total': True}
        }

        for age_group in sorted(age_groups):
            info = age_info.get(age_group, {
                'Thai_Name': age_group,
                'Min_Age': 60,
                'Max_Age': 120,
                'Is_Total': False
            })

            age_data.append({
                'Age_Group_ID': len(age_data) + 1,
                'Age_Group': age_group,
                'Age_Group_Thai': info['Thai_Name'],
                'Min_Age': info['Min_Age'],
                'Max_Age': info['Max_Age'],
                'Age_Range_Years': info['Max_Age'] - info['Min_Age'] + 1,
                'Is_Total': info['Is_Total'],
                'Sort_Order': self._get_age_order(age_group)
            })

        return pd.DataFrame(age_data)

    def _create_gender_dimension(self):
        """สร้าง Gender Dimension"""
        gender_data = [
            {'Gender_ID': 1, 'Gender': 'Male', 'Gender_Thai': 'ชาย', 'Is_Total': False},
            {'Gender_ID': 2, 'Gender': 'Female', 'Gender_Thai': 'หญิง', 'Is_Total': False},
            {'Gender_ID': 3, 'Gender': 'Total', 'Gender_Thai': 'รวม', 'Is_Total': True}
        ]
        return pd.DataFrame(gender_data)

    def _create_area_dimension(self):
        """สร้าง Area Type Dimension"""
        area_data = [
            {'Area_ID': 1, 'Area_Type': 'Total', 'Area_Thai': 'รวม', 'Is_Urban': None},
            {'Area_ID': 2, 'Area_Type': 'Municipal', 'Area_Thai': 'ในเขตเทศบาล', 'Is_Urban': True},
            {'Area_ID': 3, 'Area_Type': 'Non-Municipal', 'Area_Thai': 'นอกเขตเทศบาล', 'Is_Urban': False}
        ]
        return pd.DataFrame(area_data)

    def _create_elderly_type_dimension(self, df):
        """สร้าง Elderly Type Dimension"""
        elderly_types = df['type_older_persons'].unique()

        type_data = []
        for i, elderly_type in enumerate(sorted(elderly_types), 1):
            type_data.append({
                'Elderly_Type_ID': i,
                'Elderly_Type': elderly_type,
                'Sort_Order': i
            })

        return pd.DataFrame(type_data)

    def create_summary_tables(self, fact_tables):
        """สร้างตารางสรุปสำหรับ Power BI Dashboard"""
        summary_tables = {}

        if 'Fact_Elderly_Population' in fact_tables:
            main_fact = fact_tables['Fact_Elderly_Population']

            # 1. สรุปรายปี
            summary_tables['Summary_Yearly'] = self._create_yearly_summary(main_fact)

            # 2. สรุปตามภูมิภาค
            summary_tables['Summary_Regional'] = self._create_regional_summary(main_fact)

            # 3. สรุปตามเพศ
            summary_tables['Summary_Gender'] = self._create_gender_summary(main_fact)

            # 4. สรุปตามกลุ่มอายุ
            summary_tables['Summary_Age_Group'] = self._create_age_summary(main_fact)

        return summary_tables

    def _create_yearly_summary(self, df):
        """สร้างสรุปรายปี"""
        yearly = df[df['Gender'] == 'Total'].groupby(['Year_AD', 'Date']).agg({
            'Population': 'sum'
        }).reset_index()

        # คำนวณ Growth Rate
        yearly = yearly.sort_values('Year_AD')
        yearly['Population_Previous_Year'] = yearly['Population'].shift(1)
        yearly['Growth_Rate'] = ((yearly['Population'] - yearly['Population_Previous_Year']) / yearly['Population_Previous_Year'] * 100).round(2)
        yearly['Growth_Absolute'] = yearly['Population'] - yearly['Population_Previous_Year']

        return yearly

    def _create_regional_summary(self, df):
        """สร้างสรุปตามภูมิภาค"""
        # ข้อมูลปีล่าสุด ไม่รวมระดับประเทศ
        latest_year = df['Year_AD'].max()
        regional = df[
            (df['Year_AD'] == latest_year) &
            (df['Gender'] == 'Total') &
            (df['Area_Type'] == 'Total') &
            (df['Region'] != 'National')
        ].groupby('Region').agg({
            'Population': 'sum'
        }).reset_index()

        # คำนวณเปอร์เซ็นต์
        total_population = regional['Population'].sum()
        regional['Percentage'] = (regional['Population'] / total_population * 100).round(2)
        regional['Rank'] = regional['Population'].rank(method='dense', ascending=False).astype(int)

        return regional.sort_values('Population', ascending=False)

    def _create_gender_summary(self, df):
        """สร้างสรุปตามเพศ"""
        # ข้อมูลปีล่าสุด ระดับประเทศ
        latest_year = df['Year_AD'].max()
        gender = df[
            (df['Year_AD'] == latest_year) &
            (df['Region'] == 'National') &
            (df['Area_Type'] == 'Total') &
            (df['Age_Group'] == 'Total') &
            (df['Gender'] != 'Total')
        ].groupby('Gender').agg({
            'Population': 'sum'
        }).reset_index()

        # คำนวณสัดส่วน
        total_pop = gender['Population'].sum()
        gender['Percentage'] = (gender['Population'] / total_pop * 100).round(2)

        # คำนวณ ratio
        if len(gender) == 2:
            female_pop = gender[gender['Gender'] == 'Female']['Population'].iloc[0]
            male_pop = gender[gender['Gender'] == 'Male']['Population'].iloc[0]
            ratio = female_pop / male_pop

            gender.loc[gender['Gender'] == 'Female', 'Ratio_to_Male'] = ratio
            gender.loc[gender['Gender'] == 'Male', 'Ratio_to_Male'] = 1.0

        return gender

    def _create_age_summary(self, df):
        """สร้างสรุปตามกลุ่มอายุ"""
        # ข้อมูลปีล่าสุด ระดับประเทศ
        latest_year = df['Year_AD'].max()
        age = df[
            (df['Year_AD'] == latest_year) &
            (df['Region'] == 'National') &
            (df['Area_Type'] == 'Total') &
            (df['Gender'] == 'Total') &
            (df['Age_Group'] != 'Total')
        ].groupby(['Age_Group', 'Age_Group_Order']).agg({
            'Population': 'sum'
        }).reset_index()

        # คำนวณเปอร์เซ็นต์
        total_pop = age['Population'].sum()
        age['Percentage'] = (age['Population'] / total_pop * 100).round(2)

        return age.sort_values('Age_Group_Order')

    def export_all_datasets(self, datasets, fact_tables, dimensions, summary_tables):
        """Export ทุกอย่างออกเป็นไฟล์สำหรับ Power BI"""
        # 1. Export แยกไฟล์ CSV
        self._export_csv_files(datasets, fact_tables, dimensions, summary_tables)

        # 2. Export เป็น Excel ไฟล์เดียว (แนะนำสำหรับ Power BI)
        self._export_excel_file(datasets, fact_tables, dimensions, summary_tables)

        # 3. สร้างไฟล์ Documentation
        self._create_documentation(datasets, fact_tables, dimensions, summary_tables)

        print(f"\n✅ Export ทุกไฟล์เสร็จสิ้น ใน folder: {self.output_folder}")

    def _export_csv_files(self, datasets, fact_tables, dimensions, summary_tables):
        """Export เป็นไฟล์ CSV แยกกัน"""

        # Export Fact Tables
        for name, df in fact_tables.items():
            file_path = os.path.join(self.output_folder, f"{name}.csv")
            df.to_csv(file_path, index=False, encoding='utf-8-sig')
            print(f"📄 Export {name}.csv ({len(df)} rows)")

        # Export Dimensions
        for name, df in dimensions.items():
            file_path = os.path.join(self.output_folder, f"{name}.csv")
            df.to_csv(file_path, index=False, encoding='utf-8-sig')
            print(f"📄 Export {name}.csv ({len(df)} rows)")

        # Export Summary Tables
        for name, df in summary_tables.items():
            file_path = os.path.join(self.output_folder, f"{name}.csv")
            df.to_csv(file_path, index=False, encoding='utf-8-sig')
            print(f"📄 Export {name}.csv ({len(df)} rows)")

    def _export_excel_file(self, datasets, fact_tables, dimensions, summary_tables):
        """Export เป็น Excel ไฟล์เดียว (แนะนำสำหรับ Power BI)"""

        excel_path = os.path.join(self.output_folder, "PowerBI_ElderlyThailand_Complete.xlsx")

        with pd.ExcelWriter(excel_path, engine='openpyxl') as writer:

            # Export Fact Tables
            for name, df in fact_tables.items():
                sheet_name = name.replace('Fact_', '')[:31]  # Excel sheet name limit
                df.to_excel(writer, sheet_name=sheet_name, index=False)

            # Export Dimensions
            for name, df in dimensions.items():
                sheet_name = name.replace('Dim_', 'D_')[:31]
                df.to_excel(writer, sheet_name=sheet_name, index=False)

            # Export Summary Tables
            for name, df in summary_tables.items():
                sheet_name = name.replace('Summary_', 'S_')[:31]
                df.to_excel(writer, sheet_name=sheet_name, index=False)

        print(f"📊 Export Excel: PowerBI_ElderlyThailand_Complete.xlsx")

    def _create_documentation(self, datasets, fact_tables, dimensions, summary_tables):
        """สร้างเอกสารอธิบายข้อมูล"""

        doc_content = """# เอกสารอธิบาย Dataset สำหรับ Power BI
## ข้อมูลผู้สูงอายุประเทศไทย

### 📊 Fact Tables (ตารางข้อเท็จจริง)
"""

        for name, df in fact_tables.items():
            doc_content += f"\n#### {name}\n"
            doc_content += f"- จำนวนแถว: {len(df):,} rows\n"
            doc_content += f"- คอลัมน์: {', '.join(df.columns)}\n"
            doc_content += f"- Primary Key: {df.columns[0]}\n"

        doc_content += "\n### 🏗️ Dimension Tables (ตารางมิติ)\n"

        for name, df in dimensions.items():
            doc_content += f"\n#### {name}\n"
            doc_content += f"- จำนวนแถว: {len(df)} rows\n"
            doc_content += f"- คอลัมน์: {', '.join(df.columns)}\n"

        doc_content += "\n### 📈 Summary Tables (ตารางสรุป)\n"

        for name, df in summary_tables.items():
            doc_content += f"\n#### {name}\n"
            doc_content += f"- จำนวนแถว: {len(df)} rows\n"
            doc_content += f"- คอลัมน์: {', '.join(df.columns)}\n"

        doc_content += """

### 🔗 Relationships สำหรับ Power BI

#### Fact_Elderly_Population
- Date → Dim_Date[Date]
- Region → Dim_Region[Region] 
- Age_Group → Dim_Age_Group[Age_Group]
- Gender → Dim_Gender[Gender]
- Area_Type → Dim_Area_Type[Area_Type]

#### การใช้งานใน Power BI
1. Import ไฟล์ Excel หรือ CSV ทั้งหมด
2. สร้าง Relationships ตามที่ระบุข้างต้น
3. ใช้ Fact Tables เป็นข้อมูลหลัก
4. ใช้ Dimension Tables สำหรับ Filter และ Slicer
5. ใช้ Summary Tables สำหรับ Quick Insights

### 📝 หมายเหตุ
- ข้อมูลปี: ทั้ง พ.ศ. (Year_BE) และ ค.ศ. (Year_AD)
- ข้อมูลเวลา: มี Date column สำหรับ Time Intelligence
- การเรียงลำดับ: มี Sort_Order ใน Dimension tables
- ข้อมูล Total: แยกจาก Detail data ด้วย Is_Total flag
"""

        doc_path = os.path.join(self.output_folder, "Dataset_Documentation.md")
        with open(doc_path, 'w', encoding='utf-8') as f:
            f.write(doc_content)

        print(f"📋 สร้างเอกสาร: Dataset_Documentation.md")


# =============================================================================
# Integration Functions - รวม ML + Power BI
# =============================================================================

class IntegratedElderlyAnalysis:
    """
    คลาสรวมการวิเคราะห์ ML และการสร้าง Power BI Dataset
    """

    def __init__(self, output_folder='Complete_Analysis'):
        self.output_folder = output_folder
        self.ml_analyzer = None
        self.powerbi_generator = None
        self.results = {}
        self._create_output_folder()

    def _create_output_folder(self):
        """สร้างโฟลเดอร์หลัก"""
        if not os.path.exists(self.output_folder):
            os.makedirs(self.output_folder)

        # สร้างโฟลเดอร์ย่อย
        ml_folder = os.path.join(self.output_folder, 'ML_Results')
        powerbi_folder = os.path.join(self.output_folder, 'PowerBI_Datasets')

        if not os.path.exists(ml_folder):
            os.makedirs(ml_folder)
        if not os.path.exists(powerbi_folder):
            os.makedirs(powerbi_folder)

        print(f"📁 สร้างโฟลเดอร์ {self.output_folder}")

    def run_complete_analysis(self, file_paths):
        """รันการวิเคราะห์แบบครบครัน"""

        print("🚀 เริ่มการวิเคราะห์แบบครบครัน")
        print("="*60)

        # ขั้นตอนที่ 1: Machine Learning Analysis
        print("\n🤖 ขั้นตอนที่ 1: Machine Learning Analysis")
        ml_results = self._run_ml_analysis(file_paths)

        # ขั้นตอนที่ 2: Power BI Dataset Generation
        print("\n📊 ขั้นตอนที่ 2: Power BI Dataset Generation")
        powerbi_results = self._run_powerbi_generation(file_paths)

        # ขั้นตอนที่ 3: Integration
        print("\n🔗 ขั้นตอนที่ 3: Integration ML + Power BI")
        integrated_results = self._integrate_results(ml_results, powerbi_results)

        # ขั้นตอนที่ 4: Generate Combined Report
        print("\n📋 ขั้นตอนที่ 4: Generate Combined Report")
        self._generate_combined_report(integrated_results)

        print("\n🎉 การวิเคราะห์แบบครบครันเสร็จสิ้น!")

        return integrated_results

    def _run_ml_analysis(self, file_paths):
        """รัน ML Analysis"""

        self.ml_analyzer = ElderlyMLAnalyzer(
            os.path.join(self.output_folder, 'ML_Results')
        )

        # โหลดข้อมูล
        datasets = self.ml_analyzer.load_and_prepare_data(file_paths)

        # การพยากรณ์
        forecast_results, forecast_performance = self.ml_analyzer.population_forecasting(years_ahead=10)

        # การจัดกลุ่ม
        clustering_results = self.ml_analyzer.demographic_clustering()

        # การวิเคราะห์แนวโน้ม
        trend_results = self.ml_analyzer.trend_analysis()

        # สร้างรายงาน Insights
        insights = self.ml_analyzer.generate_insights_report()

        # Export ผลลัพธ์
        self.ml_analyzer.export_ml_results()

        return {
            'datasets': datasets,
            'forecast_results': forecast_results,
            'forecast_performance': forecast_performance,
            'clustering_results': clustering_results,
            'trend_results': trend_results,
            'insights': insights
        }

    def _run_powerbi_generation(self, file_paths):
        """รัน Power BI Dataset Generation"""

        self.powerbi_generator = PowerBIDatasetGenerator(
            os.path.join(self.output_folder, 'PowerBI_Datasets')
        )

        # โหลดและทำความสะอาดข้อมูล
        datasets = self.powerbi_generator.load_and_clean_data(file_paths)

        # สร้าง Fact Tables
        fact_tables = self.powerbi_generator.create_fact_tables(datasets)

        # สร้าง Dimension Tables
        dimensions = self.powerbi_generator.create_dimension_tables(datasets)

        # สร้าง Summary Tables
        summary_tables = self.powerbi_generator.create_summary_tables(fact_tables)

        # Export ทุกอย่าง
        self.powerbi_generator.export_all_datasets(
            datasets, fact_tables, dimensions, summary_tables
        )

        return {
            'datasets': datasets,
            'fact_tables': fact_tables,
            'dimensions': dimensions,
            'summary_tables': summary_tables
        }

    def _integrate_results(self, ml_results, powerbi_results):
        """รวมผลลัพธ์ ML และ Power BI"""

        # เพิ่ม ML Results เข้าไปใน Power BI Dataset
        ml_tables = self._create_ml_powerbi_tables(ml_results)

        # Export รวม ML + Power BI
        self._export_integrated_dataset(powerbi_results, ml_tables)

        # สร้าง DAX Measures ที่รวม ML
        self._create_enhanced_dax_measures(ml_results)

        return {
            'ml_results': ml_results,
            'powerbi_results': powerbi_results,
            'ml_tables': ml_tables,
            'status': 'completed'
        }

    def _create_ml_powerbi_tables(self, ml_results):
        """สร้างตาราง ML สำหรับ Power BI"""

        ml_tables = {}

        # 1. ML Predictions Table
        if 'forecast_results' in ml_results:
            predictions = ml_results['forecast_results']

            # เพิ่มคอลัมน์สำหรับ Power BI
            predictions_df = predictions.copy()
            predictions_df['Date'] = pd.to_datetime(predictions_df['year'].astype(str) + '-01-01')
            predictions_df['Year_AD'] = predictions_df['year']
            predictions_df['Year_BE'] = predictions_df['year'] + 543
            predictions_df['Prediction_ID'] = range(1, len(predictions_df) + 1)

            # แปลงเพศเป็นภาษาอังกฤษ
            predictions_df['Gender'] = predictions_df['sex'].replace({
                'ชาย': 'Male', 'หญิง': 'Female', 'รวม': 'Total'
            })

            ml_tables['ML_Predictions'] = predictions_df[[
                'Prediction_ID', 'Date', 'Year_AD', 'Year_BE',
                'Gender', 'age_group', 'predicted_population'
            ]]

        # 2. ML Clustering Table
        if 'clustering_results' in ml_results:
            clustering = ml_results['clustering_results']['kmeans']['cluster_assignments']

            cluster_df = clustering.reset_index()
            cluster_df['Cluster_ID'] = range(1, len(cluster_df) + 1)
            cluster_df['Region'] = cluster_df['index'].map({
                'ทั่วประเทศ': 'National',
                'กรุงเทพมหานคร': 'Bangkok',
                'ภาคกลาง': 'Central',
                'ภาคเหนือ': 'Northern',
                'ภาคตะวันออกเฉียงเหนือ': 'Northeastern',
                'ภาคใต้': 'Southern'
            })

            ml_tables['ML_Clustering'] = cluster_df[[
                'Cluster_ID', 'Region', 'cluster', 'total_population'
            ]]

        # 3. ML Model Performance Table
        if 'forecast_performance' in ml_results:
            performance = ml_results['forecast_performance']

            performance_data = []
            for model_name, metrics in performance.items():
                performance_data.append({
                    'Model_ID': len(performance_data) + 1,
                    'Model_Name': model_name,
                    'MAE': metrics['MAE'],
                    'RMSE': metrics['RMSE'],
                    'R_Squared': metrics['R²'],
                    'Is_Best_Model': model_name == min(performance.keys(),
                                                     key=lambda x: performance[x]['RMSE'])
                })

            ml_tables['ML_Model_Performance'] = pd.DataFrame(performance_data)

        return ml_tables

    def _export_integrated_dataset(self, powerbi_results, ml_tables):
        """Export Dataset ที่รวม ML + Power BI"""

        excel_path = os.path.join(self.output_folder, 'PowerBI_with_ML_Complete.xlsx')

        with pd.ExcelWriter(excel_path, engine='openpyxl') as writer:

            # Export Power BI Tables
            fact_tables = powerbi_results['fact_tables']
            dimensions = powerbi_results['dimensions']
            summary_tables = powerbi_results['summary_tables']

            # Fact Tables
            for name, df in fact_tables.items():
                sheet_name = name.replace('Fact_', '')[:31]
                df.to_excel(writer, sheet_name=sheet_name, index=False)

            # Dimensions
            for name, df in dimensions.items():
                sheet_name = name.replace('Dim_', 'D_')[:31]
                df.to_excel(writer, sheet_name=sheet_name, index=False)

            # Summary Tables
            for name, df in summary_tables.items():
                sheet_name = name.replace('Summary_', 'S_')[:31]
                df.to_excel(writer, sheet_name=sheet_name, index=False)

            # ML Tables
            for name, df in ml_tables.items():
                sheet_name = name[:31]
                df.to_excel(writer, sheet_name=sheet_name, index=False)

        print(f"📊 Export รวม ML + Power BI: PowerBI_with_ML_Complete.xlsx")

    def _create_enhanced_dax_measures(self, ml_results):
        """สร้าง DAX Measures ที่รวม ML"""

        enhanced_dax = """
# Enhanced DAX Measures with Machine Learning Integration
# รวม ML Predictions และ Advanced Analytics

## 🤖 ML-Enhanced Measures

### Predicted Population (Next Year)
Predicted_Next_Year = 
VAR CurrentYear = MAX(D_Date[Year_AD])
VAR NextYear = CurrentYear + 1
VAR PredictedValue = 
    CALCULATE(
        SUM(ML_Predictions[predicted_population]),
        ML_Predictions[Year_AD] = NextYear,
        ML_Predictions[Gender] = "Total"
    )
RETURN PredictedValue

### Prediction vs Actual Variance
Prediction_Variance = 
VAR ActualCurrent = [Total_Elderly]
VAR PredictedCurrent = 
    CALCULATE(
        SUM(ML_Predictions[predicted_population]),
        ML_Predictions[Year_AD] = MAX(D_Date[Year_AD]),
        ML_Predictions[Gender] = "Total"
    )
RETURN 
    IF(
        PredictedCurrent <> 0,
        ABS(ActualCurrent - PredictedCurrent) / PredictedCurrent * 100,
        BLANK()
    )

### Best ML Model
Best_ML_Model = 
CALCULATE(
    FIRSTNONBLANK(ML_Model_Performance[Model_Name], 1),
    ML_Model_Performance[Is_Best_Model] = TRUE
)

### Model Accuracy Score
Model_Accuracy = 
VAR BestModelRMSE = 
    CALCULATE(
        MIN(ML_Model_Performance[RMSE]),
        ML_Model_Performance[Is_Best_Model] = TRUE
    )
VAR MaxRMSE = MAX(ML_Model_Performance[RMSE])
RETURN 
    IF(
        MaxRMSE <> 0,
        (1 - BestModelRMSE / MaxRMSE) * 100,
        BLANK()
    )

## 📈 Basic Measures

### Total Elderly Population
Total_Elderly = SUM(Elderly_Population[Population])

### Year over Year Growth
YoY_Growth_Percent = 
VAR CurrentYear = [Total_Elderly]
VAR PreviousYear = 
    CALCULATE(
        [Total_Elderly],
        D_Date[Year_AD] = MAX(D_Date[Year_AD]) - 1
    )
RETURN 
    IF(
        PreviousYear <> 0,
        (CurrentYear - PreviousYear) / PreviousYear * 100,
        BLANK()
    )
"""

        dax_path = os.path.join(self.output_folder, 'Enhanced_DAX_Measures.txt')
        with open(dax_path, 'w', encoding='utf-8') as f:
            f.write(enhanced_dax)

        print("✅ สร้าง Enhanced DAX Measures: Enhanced_DAX_Measures.txt")

    def _generate_combined_report(self, integrated_results):
        """สร้างรายงานรวม ML + Power BI"""

        report_html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>รายงานการวิเคราะห์ผู้สูงอายุไทยแบบครบครัน</title>
            <meta charset="utf-8">
            <style>
                body {{ font-family: 'TH Sarabun New', Arial, sans-serif; margin: 40px; line-height: 1.6; }}
                .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                          color: white; padding: 30px; text-align: center; border-radius: 10px; }}
                .section {{ margin: 30px 0; padding: 25px; border-left: 5px solid #3498db; 
                           background: #f8f9fa; border-radius: 8px; }}
                .metric-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); 
                               gap: 20px; margin: 20px 0; }}
                .metric-card {{ background: white; padding: 20px; border-radius: 10px; 
                               box-shadow: 0 4px 6px rgba(0,0,0,0.1); text-align: center; }}
                .metric-number {{ font-size: 2.5em; font-weight: bold; color: #2c3e50; }}
                .metric-label {{ color: #7f8c8d; margin-top: 10px; }}
                .feature-list {{ display: grid; grid-template-columns: 1fr 1fr; gap: 30px; }}
                .feature-item {{ background: white; padding: 20px; border-radius: 8px; 
                                box-shadow: 0 2px 4px rgba(0,0,0,0.1); }}
                .icon {{ font-size: 2em; margin-bottom: 10px; }}
                ul {{ list-style-type: none; padding-left: 0; }}
                li {{ margin: 8px 0; padding: 8px; background: #ecf0f1; border-radius: 4px; }}
                li:before {{ content: "✅"; margin-right: 10px; }}
                .highlight {{ background: #e8f5e8; border-left: 4px solid #27ae60; }}
                .warning {{ background: #fdf2e9; border-left: 4px solid #f39c12; }}
                .info {{ background: #e8f4f8; border-left: 4px solid #3498db; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>🚀 การวิเคราะห์ผู้สูงอายุไทยแบบครบครัน</h1>
                <h2>Machine Learning + Power BI Integration</h2>
                <p>รายงานเสร็จสิ้น: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            </div>
            
            <div class="section highlight">
                <h2>📊 สรุปผลลัพธ์</h2>
                <div class="metric-grid">
                    <div class="metric-card">
                        <div class="metric-number">✅</div>
                        <div class="metric-label">ML Analysis<br>เสร็จสิ้น</div>
                    </div>
                    <div class="metric-card">
                        <div class="metric-number">✅</div>
                        <div class="metric-label">Power BI Dataset<br>พร้อมใช้งาน</div>
                    </div>
                    <div class="metric-card">
                        <div class="metric-number">✅</div>
                        <div class="metric-label">Integration<br>สำเร็จ</div>
                    </div>
                    <div class="metric-card">
                        <div class="metric-number">📈</div>
                        <div class="metric-label">Enhanced DAX<br>พร้อมใช้</div>
                    </div>
                </div>
            </div>
            
            <div class="section">
                <h2>📁 ไฟล์ที่ได้</h2>
                <div class="feature-list">
                    <div class="feature-item">
                        <div class="icon">🤖</div>
                        <h3>ML Results</h3>
                        <ul>
                            <li>ML_Predictions.csv</li>
                            <li>ML_Clustering.csv</li>
                            <li>ML_Model_Performance.csv</li>
                            <li>ML_Analysis_Report.html</li>
                            <li>best_forecast_model.pkl</li>
                        </ul>
                    </div>
                    <div class="feature-item">
                        <div class="icon">📊</div>
                        <h3>Power BI Files</h3>
                        <ul>
                            <li>PowerBI_ElderlyThailand_Complete.xlsx</li>
                            <li>PowerBI_with_ML_Complete.xlsx</li>
                            <li>ไฟล์ CSV แยกทุกตาราง</li>
                            <li>Enhanced_DAX_Measures.txt</li>
                            <li>Dataset_Documentation.md</li>
                        </ul>
                    </div>
                </div>
            </div>
            
            <div style="text-align: center; margin-top: 40px; padding: 20px; background: #34495e; color: white; border-radius: 10px;">
                <h3>🎉 การวิเคราะห์เสร็จสิ้นสมบูรณ์</h3>
                <p>ระบบวิเคราะห์ผู้สูงอายุไทยพร้อมใช้งานระดับมืออาชีพ</p>
                <p><strong>Machine Learning + Power BI + Advanced Analytics</strong></p>
            </div>
        </body>
        </html>
        """

        report_path = os.path.join(self.output_folder, 'Complete_Analysis_Report.html')
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(report_html)

        print(f"✅ สร้างรายงานรวม: Complete_Analysis_Report.html")

def run_integrated_analysis():
    """รันการวิเคราะห์แบบรวม ML + Power BI"""
    print("🚀 เริ่มการวิเคราะห์แบบครบครัน - ML + Power BI")
    print("="*70)

    # สร้าง Integrated Analyzer
    integrated = IntegratedElderlyAnalysis('Complete_Analysis')

    # กำหนดไฟล์ข้อมูล
    file_paths = {
        'population_by_age': 'จำนวนประชากรอายุ 60 ปีขึ้นไป จากการสำรวจ จำแนกตามกลุ่มอายุ เพ.csv',
        'elderly_types': 'จำนวนประชากรอายุ 60 ปีขึ้นไป จำแนกตามประเภทผู้สูงอายุ เพศ และกลุ่มอายุ.csv',
        'living_arrangement': 'จำนวนผู้สูงอายุจากการสำรวจ จำแนกตามบุคคลที่ผู้สูงอายุอยู่ด้วย.csv',
        'housing_type': 'จำนวนผู้สูงอายุจากการสำรวจ จำแนกตามลักษณะการอยู่อาศัย.csv'
    }

    # รันการวิเคราะห์แบบครบครัน
    results = integrated.run_complete_analysis(file_paths)

    print("\n📁 ไฟล์ผลลัพธ์ทั้งหมด:")
    print("   📂 Complete_Analysis/")
    print("   ├── 📂 ML_Results/")
    print("   │   ├── ML_Predictions.csv")
    print("   │   ├── ML_Clustering.csv")
    print("   │   ├── ML_Model_Performance.csv")
    print("   │   ├── ML_Analysis_Report.html")
    print("   │   ├── best_forecast_model.pkl")
    print("   │   └── กราฟการวิเคราะห์ (.png)")
    print("   ├── 📂 PowerBI_Datasets/")
    print("   │   ├── PowerBI_ElderlyThailand_Complete.xlsx")
    print("   │   ├── ไฟล์ CSV แยกทุกตาราง")
    print("   │   └── Dataset_Documentation.md")
    print("   ├── PowerBI_with_ML_Complete.xlsx (🌟 แนะนำ)")
    print("   ├── Enhanced_DAX_Measures.txt")
    print("   └── Complete_Analysis_Report.html")

    return results

def run_complete_ml_analysis():
    """รันการวิเคราะห์ ML แบบครบครัน"""
    print("🚀 เริ่มการวิเคราะห์ Machine Learning")
    print("="*50)

    # สร้าง analyzer
    analyzer = ElderlyMLAnalyzer('ML_Results')

    # กำหนดไฟล์ข้อมูล
    file_paths = {
        'population_by_age': 'จำนวนประชากรอายุ 60 ปีขึ้นไป จากการสำรวจ จำแนกตามกลุ่มอายุ เพ.csv',
        'elderly_types': 'จำนวนประชากรอายุ 60 ปีขึ้นไป จำแนกตามประเภทผู้สูงอายุ เพศ และกลุ่มอายุ.csv',
        'living_arrangement': 'จำนวนผู้สูงอายุจากการสำรวจ จำแนกตามบุคคลที่ผู้สูงอายุอยู่ด้วย.csv',
        'housing_type': 'จำนวนผู้สูงอายุจากการสำรวจ จำแนกตามลักษณะการอยู่อาศัย.csv'
    }

    # ขั้นตอนการวิเคราะห์
    print("\n📂 ขั้นตอนที่ 1: โหลดและเตรียมข้อมูล")
    datasets = analyzer.load_and_prepare_data(file_paths)

    print("\n🔮 ขั้นตอนที่ 2: การพยากรณ์ประชากร")
    forecast_results, forecast_performance = analyzer.population_forecasting(years_ahead=10)

    print("\n🔍 ขั้นตอนที่ 3: การจัดกลุ่มประชากรศาสตร์")
    clustering_results = analyzer.demographic_clustering()

    print("\n📈 ขั้นตอนที่ 4: การวิเคราะห์แนวโน้ม")
    trend_results = analyzer.trend_analysis()

    print("\n📋 ขั้นตอนที่ 5: สร้างรายงาน Insights")
    insights = analyzer.generate_insights_report()

    print("\n💾 ขั้นตอนที่ 6: Export ผลลัพธ์")
    analyzer.export_ml_results()

    print("\n🎉 การวิเคราะห์ ML เสร็จสิ้นสมบูรณ์!")

    return {
        'analyzer': analyzer,
        'forecast_results': forecast_results,
        'clustering_results': clustering_results,
        'trend_results': trend_results,
        'insights': insights
    }

def run_powerbi_generation():
    """รันการสร้าง Power BI Dataset"""
    print("🚀 เริ่มสร้าง Dataset สำหรับ Power BI")
    print("="*50)

    # สร้าง Generator
    generator = PowerBIDatasetGenerator('PowerBI_Datasets')

    # กำหนดไฟล์ข้อมูล
    file_paths = {
        'population_by_age': 'จำนวนประชากรอายุ 60 ปีขึ้นไป จากการสำรวจ จำแนกตามกลุ่มอายุ เพ.csv',
        'elderly_types': 'จำนวนประชากรอายุ 60 ปีขึ้นไป จำแนกตามประเภทผู้สูงอายุ เพศ และกลุ่มอายุ.csv',
        'living_arrangement': 'จำนวนผู้สูงอายุจากการสำรวจ จำแนกตามบุคคลที่ผู้สูงอายุอยู่ด้วย.csv',
        'housing_type': 'จำนวนผู้สูงอายุจากการสำรวจ จำแนกตามลักษณะการอยู่อาศัย.csv'
    }

    # ขั้นตอนการสร้าง Dataset
    print("\n📂 ขั้นตอนที่ 1: โหลดและทำความสะอาดข้อมูล")
    datasets = generator.load_and_clean_data(file_paths)

    print("\n📊 ขั้นตอนที่ 2: สร้าง Fact Tables")
    fact_tables = generator.create_fact_tables(datasets)
    for name, df in fact_tables.items():
        print(f"✅ {name}: {len(df):,} rows")

    print("\n🏗️ ขั้นตอนที่ 3: สร้าง Dimension Tables")
    dimensions = generator.create_dimension_tables(datasets)
    for name, df in dimensions.items():
        print(f"✅ {name}: {len(df)} rows")

    print("\n📈 ขั้นตอนที่ 4: สร้าง Summary Tables")
    summary_tables = generator.create_summary_tables(fact_tables)
    for name, df in summary_tables.items():
        print(f"✅ {name}: {len(df)} rows")

    print("\n💾 ขั้นตอนที่ 5: Export Files")
    generator.export_all_datasets(datasets, fact_tables, dimensions, summary_tables)

    print("\n🎉 เสร็จสิ้น! ไฟล์ทั้งหมดพร้อมใช้งานใน Power BI")

    return {
        'generator': generator,
        'datasets': datasets,
        'fact_tables': fact_tables,
        'dimensions': dimensions,
        'summary_tables': summary_tables
    }

def create_quick_starter():
    """สร้าง Dataset เริ่มต้นอย่างรวดเร็ว"""
    print("⚡ Quick Starter สำหรับผู้เริ่มต้น")
    print("="*40)

    # ใช้เฉพาะข้อมูลหลัก
    file_paths = {
        'population_by_age': 'จำนวนประชากรอายุ 60 ปีขึ้นไป จากการสำรวจ จำแนกตามกลุ่มอายุ เพ.csv'
    }

    # สร้าง Power BI Dataset เบื้องต้น
    generator = PowerBIDatasetGenerator('Quick_Start')
    datasets = generator.load_and_clean_data(file_paths)
    fact_tables = generator.create_fact_tables(datasets)
    dimensions = generator.create_dimension_tables(datasets)
    summary_tables = generator.create_summary_tables(fact_tables)

    # Export เฉพาะไฟล์สำคัญ
    excel_path = os.path.join('Quick_Start', "ElderlyThailand_Starter.xlsx")

    with pd.ExcelWriter(excel_path, engine='openpyxl') as writer:
        # Main data
        fact_tables['Fact_Elderly_Population'].to_excel(writer, sheet_name='Main_Data', index=False)

        # Essential dimensions
        dimensions['Dim_Date'].to_excel(writer, sheet_name='Date', index=False)
        dimensions['Dim_Region'].to_excel(writer, sheet_name='Region', index=False)
        dimensions['Dim_Age_Group'].to_excel(writer, sheet_name='Age_Group', index=False)
        dimensions['Dim_Gender'].to_excel(writer, sheet_name='Gender', index=False)

        # Quick insights
        summary_tables['Summary_Yearly'].to_excel(writer, sheet_name='Yearly_Summary', index=False)

    # สร้าง Basic DAX
    basic_dax = """
# Basic DAX Measures สำหรับเริ่มต้น

### Total Elderly Population
Total_Elderly = SUM(Main_Data[Population])

### Year over Year Growth
YoY_Growth = 
VAR CurrentYear = [Total_Elderly]
VAR PreviousYear = 
    CALCULATE(
        [Total_Elderly],
        Date[Year_AD] = MAX(Date[Year_AD]) - 1
    )
RETURN 
    DIVIDE(CurrentYear - PreviousYear, PreviousYear) * 100

### Female to Male Ratio
Female_Male_Ratio = 
DIVIDE(
    CALCULATE([Total_Elderly], Gender[Gender] = "Female"),
    CALCULATE([Total_Elderly], Gender[Gender] = "Male")
)
"""

    dax_path = os.path.join('Quick_Start', "Basic_DAX_Measures.txt")
    with open(dax_path, 'w', encoding='utf-8') as f:
        f.write(basic_dax)

    print("✅ สร้าง Quick Starter เสร็จสิ้น!")
    print("📁 ไฟล์:")
    print("   - ElderlyThailand_Starter.xlsx")
    print("   - Basic_DAX_Measures.txt")

def main():
    """ฟังก์ชันหลักสำหรับเลือกโหมดการทำงาน"""

    print("🚀 ระบบวิเคราะห์ผู้สูงอายุประเทศไทย")
    print("="*50)
    print("เลือกโหมดการทำงาน:")
    print("1. 🤖 Machine Learning Analysis เท่านั้น")
    print("2. 📊 Power BI Dataset เท่านั้น")
    print("3. 🔗 การวิเคราะห์แบบครบครัน (ML + Power BI)")
    print("4. ⚡ Quick Starter สำหรับผู้เริ่มต้น")
    print("5. 📋 แสดงข้อมูลเพิ่มเติม")

    choice = input("\nป้อนหมายเลข (1-5): ").strip()

    if choice == "1":
        return run_complete_ml_analysis()
    elif choice == "2":
        return run_powerbi_generation()
    elif choice == "3":
        return run_integrated_analysis()
    elif choice == "4":
        return create_quick_starter()
    elif choice == "5":
        show_additional_info()
        return main()
    else:
        print("❌ กรุณาเลือกหมายเลข 1-5")
        return main()

def show_additional_info():
    """แสดงข้อมูลเพิ่มเติม"""

    info_text = """
🔍 ข้อมูลเพิ่มเติมเกี่ยวกับระบบ

📊 Machine Learning Features:
- การพยากรณ์ประชากรด้วย 4 โมเดล (Linear, Random Forest, Gradient Boosting, Ridge)
- การจัดกลุ่มภูมิภาคด้วย K-Means และ DBSCAN
- การวิเคราะห์แนวโน้มและจุดเปลี่ยนแปลง
- Principal Component Analysis (PCA)
- รายงาน HTML แบบครบครัน

🏗️ Power BI Features:
- Star Schema Design สำหรับประสิทธิภาพสูง
- Fact Tables, Dimension Tables, Summary Tables
- DAX Measures สำหรับ Advanced Analytics
- Time Intelligence และ KPIs
- เอกสารประกอบครบครัน

📁 ไฟล์ที่ได้:
- Excel files สำหรับ Power BI
- CSV files แยกตาราง
- ML Models (.pkl)
- รายงาน HTML
- DAX Measures
- เอกสารประกอบ

💡 แนะนำ:
- เริ่มต้นด้วย Quick Starter
- ศึกษาเอกสารประกอบก่อนใช้งาน
- ใช้ไฟล์ Excel สำหรับ Power BI
"""

    print(info_text)
    input("\nกด Enter เพื่อกลับไปเมนูหลัก...")

if __name__ == "__main__":
    # รันโปรแกรมหลัก
    try:
        results = main()
        print(f"\n✨ การดำเนินการเสร็จสิ้น!")
    except KeyboardInterrupt:
        print("\n\n⏹️ ยกเลิกการทำงานโดยผู้ใช้")
    except Exception as e:
        print(f"\n❌ เกิดข้อผิดพลาด: {str(e)}")
        print("💡 กรุณาตรวจสอบไฟล์ข้อมูลและลองใหม่อีกครั้ง")