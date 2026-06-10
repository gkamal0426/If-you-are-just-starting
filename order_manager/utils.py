import logging

def filter_fields(trade):
    return {
        "User_ID": trade.get('actId'),
        "Trade_Date": trade.get('flDt'),
        "Strike": trade.get('stkPrc'),
        "Trade_Symbol": trade.get('trdSym'),
        "Option_Type": trade.get('optTp'),
        "Quantity": trade.get('fldQty'),
        "Order_No": trade.get('nOrdNo'),
        "Trans_Type" : trade.get('trnsTp'),
        "Time": trade.get('exTm'),
        "Price": float(trade.get('avgPrc'))
    }

def display_executed_trades(report):
    if not report:
        logging.error("❌ No trades to display.")
        return
    logging.info("\n📋 Executed trade details")
    print("=" * 60)
    for i, RPT in enumerate(report, start=1):
        logging.info(f"🧾 {RPT.get('Option_Type')} Strike")
        logging.info(f"Time : {RPT.get('Time')}")
        logging.info(f"Order_no : {RPT.get('Order_No')}")
        logging.info(f"Symbol : {RPT.get('Trade_Symbol')}")
        logging.info(f"Quantity : {RPT.get('Quantity')}")
        logging.info(f"Avg Price : {RPT.get('Price')}")
        print("-" * 60)
