import cv2 
import numpy as np
import dearpygui.dearpygui as dpg
import config
from contact import *

    
old_frame_time=0.0
new_frame_time=0.0


def change_visibility(sender,_,obj):
  visibility=not dpg.get_item_user_data(obj)
  dpg.configure_item(obj,show=visibility,user_data=bool(visibility))
  dpg.configure_item(f"{obj}_close",show=bool(visibility))
  dpg.configure_item(f"{obj}_open",show=bool(not visibility))


def generate_blank_texture(width,height):
    blank_frame = np.zeros((height, width, 3), dtype=np.uint8)
    return blank_frame


def  init_texture_registry(height,width):
    with dpg.texture_registry(tag="texture_registry"):
        initial_frame = np.zeros((height, width, 4), dtype=np.float32)
        initial_frame[:, :, 3] = 0.0
        dpg.add_raw_texture(
                width=width,
                height=height,
                default_value=initial_frame.ravel(),
                format=dpg.mvFormat_Float_rgba,
                tag="camera_texture"
                )
        dpg.add_raw_texture(
                width=width,
                height=height,
                default_value=initial_frame.ravel(),
                format=dpg.mvFormat_Float_rgba,
                tag="output_texture"
                )
        initial_frame = np.zeros((160, 160, 4), dtype=np.float32)
        initial_frame[:, :, 3] = 0.0
        dpg.add_raw_texture(
                width=160,
                height=160,
                default_value=initial_frame.ravel(),
                format=dpg.mvFormat_Float_rgba,
                tag="selected_target_texture"
                )




def change_rendering_toggle_switch(sender):
    if sender=="only_moving_visible_checkbox":
        config.only_moving_visible=dpg.get_value(sender)
        config.display_color_image=False
        config.display_movement_overlay=False
        dpg.set_value("color_video_overlay_checkbox",False)
        dpg.set_value("movement_overlay_checkbox",False)
        return
    elif sender=="color_video_overlay_checkbox":
        config.display_color_image=dpg.get_value(sender)
        dpg.set_value("only_moving_visible_checkbox",False)
        config.only_moving_visible=False
    elif sender=="movement_overlay_checkbox":
        config.display_movement_overlay=dpg.get_value(sender)
        dpg.set_value("only_moving_visible_checkbox",False)
        config.only_moving_visible=False
    elif sender=="frame_delta_for_arrow_checkbox":
        config.use_frame_delta_for_Arrow=dpg.get_value(sender)
        dpg.configure_item(item="prediction_arrow_length_slider",show=(not dpg.get_value(sender)))

    elif sender=="render_contacts_overlay_checkbox":
        config.render_contacts_overlay=dpg.get_value(sender)
        dpg.configure_item(item="render_selected_contact_history_checkbox",show=(dpg.get_value(sender)))
    elif sender=="render_selected_contact_history_checkbox":
        config.show_history=dpg.get_value(sender)



    




def init_GUI(width,height):
    dpg.create_context()
    dpg.create_viewport(title='test', width=800, height=600)
    dpg.setup_dearpygui()
    dpg.show_viewport()
    #dpg.show_item_registry()
    #dpg.show_debug()
    #dpg.show_metrics()
    
    
    init_texture_registry(height,width)
    with dpg.window(label="Example Window",tag="Primary_Window"):
        with dpg.group(horizontal=True):
            with dpg.child_window(width=160, border=True,tag="side_window",user_data=True,resizable_x=True):
                with dpg.table(header_row=False, borders_innerH=False, borders_outerH=False,borders_innerV=False, borders_outerV=False):
                    # Column 1: close button
                    dpg.add_table_column(width_fixed=True)
                    # Column 2: works with column 4 to Center the title
                    dpg.add_table_column(width_stretch=True)
                    # Column 3: title
                    dpg.add_table_column(width_fixed=True)
                    # Column 4: works with column 2 to Center the title
                    dpg.add_table_column(width_stretch=True)
                    with dpg.table_row():
                        dpg.add_button(label="X",tag="side_window_close",user_data="side_window", callback=change_visibility)
                        dpg.add_spacer()
                        dpg.add_text("settings")
                        dpg.add_spacer()
                dpg.add_separator(tag="separator")
                dpg.add_image(texture_tag="selected_target_texture",tag="selected_target_obj")
                
                with dpg.group(horizontal=True):
                    with dpg.file_dialog(directory_selector=False, show=False, callback=on_file_select, tag="picker"):
                        dpg.add_file_extension(".mp4")
                    dpg.add_button(label="select video", callback=lambda: dpg.show_item("picker"))
                    dpg.add_checkbox(label="use camera",tag="use_camera_checkbox",callback=lambda sender:vars(config).update({"use_camera":dpg.get_value(sender)}))
                dpg.add_slider_int(label="sensitivity",callback=lambda sender:vars(config).update({"sensitivity":dpg.get_value(sender)}),min_value=1,max_value=100,default_value=config.sensitivity)
                dpg.add_slider_int(label="minimum size",callback=lambda sender:vars(config).update({"minimum_size":dpg.get_value(sender)}),min_value=1,max_value=600,default_value=config.minimum_size)
                dpg.add_slider_int(label="minimum gate size",callback=lambda sender:vars(config).update({"minimum_start_gate_size":dpg.get_value(sender)}),min_value=1,max_value=255,default_value=config.minimum_start_gate_size)
                dpg.add_slider_int(label="position prediction leniency size",callback=lambda sender:vars(config).update({"prediction_leniency":dpg.get_value(sender)}),min_value=1,max_value=500,default_value=config.prediction_leniency)
                dpg.add_slider_int(label="prediction arrow length",id="prediction_arrow_length_slider",callback=lambda sender:vars(config).update({"prediction_arrow_length_slider":dpg.get_value(sender)}),min_value=1,max_value=200,default_value=config.prediction_arrow_length_slider)
                dpg.add_checkbox(label='use "Frame Delta" for position prediction Arrow',id="frame_delta_for_arrow_checkbox",callback=change_rendering_toggle_switch,default_value=config.use_frame_delta_for_Arrow)
                dpg.add_checkbox(label='display color video output',id="color_video_overlay_checkbox",callback=change_rendering_toggle_switch,default_value=config.display_color_image)
                dpg.add_checkbox(label='display "movement overlay"',id="movement_overlay_checkbox",callback=change_rendering_toggle_switch,default_value=config.display_movement_overlay)
                dpg.add_checkbox(label='only movement visible',id="only_moving_visible_checkbox",callback=change_rendering_toggle_switch,default_value=config.only_moving_visible)
                dpg.add_checkbox(label='render contacts overlay',id="render_contacts_overlay_checkbox",callback=change_rendering_toggle_switch,default_value=config.render_contacts_overlay)
                dpg.add_checkbox(label='render selected contact history',id="render_selected_contact_history_checkbox",callback=change_rendering_toggle_switch,default_value=config.show_history)
                

            with dpg.child_window(width=-1, border=False,tag="image_window"):
                with dpg.group(horizontal=True):
                    with dpg.child_window(width=30, border=True,tag="side_window_open",show=False): #the tag is inverted because it is the action in which it does not what it is
                        dpg.add_button(label="O",tag="side_window_open_button",user_data="side_window", callback=change_visibility)
                    dpg.add_image(texture_tag="output_texture",tag="output_texture_obj")

    #for selecting a contact
    dpg.set_primary_window("Primary_Window", True)
    with dpg.item_handler_registry(tag="image_click_handler"):
        dpg.add_item_clicked_handler(callback=on_image_click,button=dpg.mvMouseButton_Left)
    with dpg.item_handler_registry(tag="side_bar_resize_handler"):
        dpg.add_item_resize_handler(callback=on_side_bar_resize)
    dpg.bind_item_handler_registry("output_texture_obj", "image_click_handler")
    dpg.bind_item_handler_registry("side_window", "side_bar_resize_handler")




def convert_for_dpg(image):
  # Convert BGR to RGBA
  image_dpg=cv2.cvtColor(image, cv2.COLOR_BGR2RGBA)
  # Convert uint8 [0, 255] to float32 [0, 1]
  image_dpg = image_dpg.astype(np.float32) / 255.0
  image_dpg.flatten()
  return image_dpg

def get_difference_in_pos(coordinate_1:tuple[int,int],coordinate_2:tuple[int,int])->float:
    return ((coordinate_1[0] - coordinate_2[0])**2+(coordinate_1[1] - coordinate_2[1])**2)**0.5



def get_frame_delta(old_frame_number:int,new_frame_number:int):
    return new_frame_number-old_frame_number


def overlay_selection(output_frame,color_frame,mask):
    
    if config.only_moving_visible:
        output_frame[mask==255] = color_frame[mask==255]
        return output_frame
    
    if config.display_color_image:
        output_frame=color_frame
    if config.display_movement_overlay:
        output_frame[mask==255] = [255, 255, 255]
    return output_frame

def update_selected_target_window(frame):

    if dpg.is_item_visible("selected_target_obj"):
        if contact.selected_contact!=None:
            target=contact.selected_contact
            b_box_2=int(target.b_box_size/2)
            b_box=target.b_box_size
            start_x=target.x-b_box_2 if target.x-b_box_2 > 0 else 0
            start_y=target.y-b_box_2 if target.y-b_box_2 > 0 else 0
            selected_target=frame[start_y : (target.y-b_box_2)+b_box, start_x : (target.x-b_box_2)+b_box]
            size=dpg.get_item_width("selected_target_obj")
            if selected_target.any():
                selected_target=cv2.resize(selected_target, (size,size), interpolation=cv2.INTER_LINEAR)
            else:
                selected_target=generate_blank_texture(size,size)
            dpg.set_value("selected_target_texture", helpers.convert_for_dpg(selected_target))


            

def on_side_bar_resize(_, app_data):
    size,_=dpg.get_item_rect_size(app_data)
    size=size-16
    if dpg.does_item_exist("selected_target_texture"):
        dpg.delete_item("selected_target_texture")
        dpg.remove_alias("selected_target_texture")
        
    initial_frame = np.zeros((size, size, 4), dtype=np.float32)
    initial_frame[:, :, 3] = 0.0
    dpg.add_raw_texture(
        width=size,
        height=size,
        default_value=initial_frame.ravel(),
        format=dpg.mvFormat_Float_rgba,
        tag="selected_target_texture",
        parent="texture_registry"
    )
    dpg.configure_item("selected_target_obj", texture_tag="selected_target_texture", width=size, height=size)


def on_file_select(_,app_data):
    config.use_camera=False
    config.vid=app_data["file_path_name"]
    config.update_video_capture=True
    dpg.set_value("use_camera_checkbox",False)


def on_image_click(_, app_data):
    
    # Get global mouse coordinates and the image's top-left corner
    mouse_x, mouse_y = dpg.get_mouse_pos(local=False)
    img_x, img_y = dpg.get_item_rect_min(app_data[1])
    
    # Calculate coordinates relative to the image
    rel_x = mouse_x - img_x
    rel_y = mouse_y - img_y
    print("-----------------------")
    print(f"rel_x:{rel_x}")
    print(f"rel_y:{rel_y}")
    contact.update_selected(rel_x,rel_y)


def combine_render_options(width,height,color_frame,mask):
    output_frame=helpers.generate_blank_texture(width,height)
    if config.only_moving_visible:
        output_frame[mask==255] = color_frame[mask==255]
    else:
        if config.display_color_image:
            output_frame=color_frame
        if config.display_movement_overlay:
            output_frame[mask==255] = [255, 255, 255]
    if config.render_contacts_overlay:
        contact.render_contacts(output_frame)
    return output_frame





