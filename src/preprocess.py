import cv2
import numpy as np

# note: adjust parameters into adaptivethresholding
def preprocess(img, blur):
  # khong can resize input image thanh fixed size
  # vi homography se dua input image ve cung size template

  # convert into grayscale
  # input: any format, read as BGR
  img = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

  # giam nhieu truoc khi tang do tuong phan
  # C1: gaussian blur
  if blur == "gaussian":
    img = cv2.GaussianBlur(img, (15, 15), 0)
  # C2: bilateral filtering
  elif blur == "bilateral":
    img = cv2.bilateralFilter(img, 9, 75, 75)

  # tang contrast (optional - bo sung neu image thresholding van chua hieu qua)

  # nhi phan anh thanh den trang <-> image thresholding
  retval, img_thresh = cv2.threshold(img, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, 11, 7)
  return img_thresh