"""AWS client factory. Clients are created once and cached by Streamlit -
creating them (or fetching secrets) on every rerun would be slow and costly."""
import streamlit as st

import config


@st.cache_resource
def bedrock():
    return config.session().client("bedrock-runtime", region_name=config.BEDROCK_REGION)


@st.cache_resource
def s3():
    return config.session().client("s3", region_name=config.AWS_REGION)


@st.cache_resource
def cloudwatch_logs():
    return config.session().client("logs", region_name=config.AWS_REGION)
