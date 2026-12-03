LOCAL_PATH := $(call my-dir)
include $(CLEAR_VARS)
LOCAL_MODULE := libbt-vendor
LOCAL_SRC_FILES := src/bt_vendor_hci.c src/conf.c src/hardware.c src/upio.c src/ubcsp.c src/userial_vendor.c
LOCAL_C_INCLUDES := $(LOCAL_PATH) $(LOCAL_PATH)/src
LOCAL_CFLAGS := -DVENDOR_LIB_CONF_FILE='"/vendor/etc/bluetooth/bt_vendor.conf"' \
                -DSHOW_PACKET_ERRORS=0 -DSHOW_LE_STATES=0 \
                -Wno-everything
LOCAL_LDLIBS := -llog
include $(BUILD_SHARED_LIBRARY)
