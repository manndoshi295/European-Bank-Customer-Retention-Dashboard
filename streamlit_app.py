import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(page_title='European Bank Retention Dashboard', layout='wide')

@st.cache_data
def load_data():
    df = pd.read_csv('European_Bank.csv')
    df['EngagementTier'] = np.where(df['IsActiveMember'] == 1, 'Active', 'Inactive')
    df['RelationshipStrengthIndex'] = df['IsActiveMember'] * 50 + df['NumOfProducts'] * 20 + df['HasCrCard'] * 10 + (df['Balance'] > 0).astype(int) * 20
    df['HighValueDisengaged'] = ((df['Balance'] >= df['Balance'].quantile(0.75)) | (df['EstimatedSalary'] >= df['EstimatedSalary'].quantile(0.75))) & (df['IsActiveMember'] == 0)
    return df

df = load_data()

st.title('European Bank Customer Retention Dashboard')
st.markdown('Behavioral churn analytics focused on engagement, product depth, and relationship strength')

st.sidebar.header('Filters')
engagement_filter = st.sidebar.multiselect('Engagement Tier', options=sorted(df['EngagementTier'].unique()), default=sorted(df['EngagementTier'].unique()))
geography_filter = st.sidebar.multiselect('Geography', options=sorted(df['Geography'].unique()), default=sorted(df['Geography'].unique()))
gender_filter = st.sidebar.multiselect('Gender', options=sorted(df['Gender'].unique()), default=sorted(df['Gender'].unique()))
credit_card_filter = st.sidebar.multiselect('Has Credit Card', options=df['HasCrCard'].unique(), default=list(df['HasCrCard'].unique()))
age_range = st.sidebar.slider('Age', int(df['Age'].min()), int(df['Age'].max()), (int(df['Age'].min()), int(df['Age'].max())))
tenure_range = st.sidebar.slider('Tenure', int(df['Tenure'].min()), int(df['Tenure'].max()), (int(df['Tenure'].min()), int(df['Tenure'].max())))
credit_score_range = st.sidebar.slider('Credit Score', int(df['CreditScore'].min()), int(df['CreditScore'].max()), (int(df['CreditScore'].min()), int(df['CreditScore'].max())))
product_range = st.sidebar.slider('Number of Products', int(df['NumOfProducts'].min()), int(df['NumOfProducts'].max()), (int(df['NumOfProducts'].min()), int(df['NumOfProducts'].max())))
balance_range = st.sidebar.slider('Balance Range', float(df['Balance'].min()), float(df['Balance'].max()), (float(df['Balance'].min()), float(df['Balance'].max())))
salary_range = st.sidebar.slider('Salary Range', float(df['EstimatedSalary'].min()), float(df['EstimatedSalary'].max()), (float(df['EstimatedSalary'].min()), float(df['EstimatedSalary'].max())))

filtered_df = df[(df['EngagementTier'].isin(engagement_filter)) & (df['Geography'].isin(geography_filter)) & (df['Gender'].isin(gender_filter)) & (df['Age'].between(age_range[0], age_range[1])) & (df['Tenure'].between(tenure_range[0], tenure_range[1])) & (df['CreditScore'].between(credit_score_range[0], credit_score_range[1])) & (df['NumOfProducts'].between(product_range[0], product_range[1])) & (df['Balance'].between(balance_range[0], balance_range[1])) & (df['HasCrCard'].isin(credit_card_filter)) & (df['EstimatedSalary'].between(salary_range[0], salary_range[1]))]

col1, col2, col3, col4 = st.columns(4)
col1.metric('Customers', len(filtered_df))
col2.metric('Churn Rate', str(round(filtered_df['Exited'].mean() * 100, 2)) + '%')
col3.metric('Active Rate', str(round(filtered_df['IsActiveMember'].mean() * 100, 2)) + '%')
col4.metric('Avg Products', round(filtered_df['NumOfProducts'].mean(), 2))

st.subheader('Engagement vs Churn Overview')
engagement_view = filtered_df.groupby('EngagementTier', as_index=False)['Exited'].mean()
st.bar_chart(engagement_view.set_index('EngagementTier'))

st.subheader('Product Utilization Impact')
product_view = filtered_df.groupby('NumOfProducts', as_index=False)['Exited'].mean()
st.line_chart(product_view.set_index('NumOfProducts'))

st.subheader('High-Value Disengaged Customers')
hvd = filtered_df[filtered_df['HighValueDisengaged']]
st.dataframe(hvd[['CustomerId', 'Surname', 'Geography', 'Balance', 'EstimatedSalary', 'NumOfProducts', 'Exited']].head(50))

st.subheader('Retention Strength Scoring Panel')
st.dataframe(filtered_df[['CustomerId', 'Surname', 'EngagementTier', 'NumOfProducts', 'HasCrCard', 'RelationshipStrengthIndex', 'Exited']].head(100))
