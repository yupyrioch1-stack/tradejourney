import streamlit as st
import pandas as pd
import os
from datetime import datetime
import plotly.express as px

st.set_page_config(page_title="Pro Trading Journal", layout="wide")

# UI Styling
st.markdown("""
    <style>
    .stMetric {
        background-color: #1e2130;
        padding: 15px;
        border-radius: 10px;
        border-left: 5px solid #4e73df;
    }
    </style>
    """, unsafe_allow_html=True)

st.title("📈 Pro Trading Dashboard")

FILE_NAME = 'trades_final_v1.csv'

# Database Setup
if not os.path.isfile(FILE_NAME):
    df = pd.DataFrame(columns=['Date', 'Account', 'Currency', 'Symbol', 'Action', 'Entry', 'Exit', 'Size', 'P&L', 'Status', 'Chart_URL', 'Remark'])
    df.to_csv(FILE_NAME, index=False)

# --- SIDEBAR: အချက်အလက်အသစ်ထည့်ရန် ---
st.sidebar.header("Add New Trade")
account_name = st.sidebar.selectbox("Select Account", ["Personal Fund", "Prop Firm", "Savings", "Other"])
currency = st.sidebar.radio("Currency", ["USD ($)", "THB (฿)"], horizontal=True)
symbol = st.sidebar.text_input("Ticker")
action = st.sidebar.selectbox("Action", ["Buy", "Sell"])
entry = st.sidebar.number_input("Entry Price", format="%.5f")
exit = st.sidebar.number_input("Exit Price", format="%.5f")
size = st.sidebar.number_input("Position Size", format="%.5f")
chart_url = st.sidebar.text_input("Chart URL (TradingView)")
remark = st.sidebar.text_area("Remark")

if st.sidebar.button("Save Trade"):
    if symbol:
        pnl = (exit - entry) * size if action == "Buy" else (entry - exit) * size
        curr_code = "USD" if "USD" in currency else "THB"
        new_data = pd.DataFrame([[datetime.now().strftime("%Y-%m-%d %H:%M"), account_name, curr_code, symbol, action, entry, exit, size, pnl, "Win" if pnl > 0 else "Loss", chart_url, remark]], 
                                columns=['Date', 'Account', 'Currency', 'Symbol', 'Action', 'Entry', 'Exit', 'Size', 'P&L', 'Status', 'Chart_URL', 'Remark'])
        new_data.to_csv(FILE_NAME, mode='a', header=False, index=False)
        st.rerun()

# --- MAIN PAGE: Analysis & History ---
try:
    full_df = pd.read_csv(FILE_NAME)
    
    if not full_df.empty:
        st.subheader("🔍 Filter Options")
        all_accounts = full_df['Account'].unique().tolist()
        selected_accs = st.multiselect("အကောင့်များကို ရွေးချယ်ပါ -", all_accounts, default=all_accounts)
        
        df = full_df[full_df['Account'].isin(selected_accs)].copy()

        if not df.empty:
            # 2. Performance Metrics
            st.write("### Account Summary")
            u_currencies = df['Currency'].unique()
            m_cols = st.columns(len(u_currencies) + 1)

            for i, curr in enumerate(u_currencies):
                curr_pnl = df[df['Currency'] == curr]['P&L'].sum()
                sign = "$" if curr == "USD" else "฿"
                m_cols[i].metric(f"Total {curr}", f"{sign}{curr_pnl:,.2f}")
            
            win_rate = (len(df[df['Status'] == 'Win']) / len(df)) * 100
            m_cols[-1].metric("Total Win Rate", f"{win_rate:.1f}%")

            st.divider()

            # 3. Monthly Bar Chart
            st.subheader("Monthly Profit Analysis 📊")
            df['Date_dt'] = pd.to_datetime(df['Date'])
            df['Month'] = df['Date_dt'].dt.strftime('%b %Y')
            monthly_summary = df.groupby('Month')['P&L'].sum().reset_index()
            
            fig = px.bar(monthly_summary, x='Month', y='P&L', 
                         color='P&L', color_continuous_scale=['red', 'green'])
            st.plotly_chart(fig, use_container_width=True)

            st.divider()

            # 4. Data Table & DELETE FUNCTION (REFIXED)
            st.subheader("Trade History")
            
            # Index ကို Column တစ်ခုအနေနဲ့ ထုတ်လိုက်တာက ဖျက်တဲ့နေရာမှာ ပိုတိကျစေပါတယ်
            df_with_idx = df.copy()
            df_with_idx['Select'] = False
            
            edited_df = st.data_editor(
                df_with_idx.iloc[::-1], # ဇယားမှာ နောက်ဆုံးကောင်ကို အပေါ်မှာပြ
                column_config={
                    "Chart_URL": st.column_config.LinkColumn("Chart"),
                    "P&L": st.column_config.NumberColumn("Profit/Loss", format="%.2f"),
                    "Select": st.column_config.CheckboxColumn("Delete?")
                },
                disabled=[c for c in df_with_idx.columns if c != 'Select'],
                use_container_width=True, hide_index=True
            )

            if st.button("Delete Selected Trades"):
                # Select လုပ်မထားတဲ့ Data တွေကိုပဲ ယူမယ်
                # ဇယားမှာပြထားတဲ့ Index တွေမဟုတ်ဘဲ မူရင်း Row တွေကိုပဲ ကျန်ခဲ့စေမှာပါ
                indices_to_delete = edited_df[edited_df['Select'] == True].index
                
                # မူရင်း full_df ထဲကနေ ရွေးထားတဲ့ index တွေကို ဖယ်ထုတ်လိုက်တာပါ
                updated_full_df = full_df.drop(indices_to_delete)
                
                # CSV ထဲ ပြန်သိမ်းမယ်
                updated_full_df.to_csv(FILE_NAME, index=False)
                st.success("ရွေးချယ်ထားသော Trade များကို ဖျက်ပြီးပါပြီ။")
                st.rerun()

        else:
            st.warning("ရွေးချယ်ထားသော အကောင့်များတွင် Data မရှိပါ။")
    else:
        st.info("အချက်အလက်များ ထည့်သွင်းရန် စောင့်ဆိုင်းနေပါသည်။")

except Exception as e:
    st.error(f"Error: {e}")