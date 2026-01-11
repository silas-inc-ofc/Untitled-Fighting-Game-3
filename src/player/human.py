

import pygame#
import os
import numpy as np
import cv2
import random
from numba import njit

SCREEN_WIDTH, SCREEN_HEIGHT = 950,750



def tint_image(image: pygame.Surface, hue_shift: float) -> pygame.Surface:
    """Returns a new Surface with hue shifted by hue_shift (0–360 degrees)."""
    image = image.convert_alpha()

    arr = pygame.surfarray.pixels3d(image).copy()
    print(arr)
    alpha = pygame.surfarray.pixels_alpha(image).copy()

    arr = arr.astype(np.float32) / 255.0
    r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]         
    maxc = np.max(arr, axis=-1)
    minc = np.min(arr, axis=-1)
    v = maxc
    s = np.where(maxc == 0, 0, (maxc - minc) / maxc)

    h = np.zeros_like(maxc)
    mask = maxc == minc
    h[~mask & (maxc == r)] = (g - b)[~mask & (maxc == r)] / (maxc - minc)[~mask & (maxc == r)]
    h[~mask & (maxc == g)] = 2.0 + (b - r)[~mask & (maxc == g)] / (maxc - minc)[~mask & (maxc == g)]
    h[~mask & (maxc == b)] = 4.0 + (r - g)[~mask & (maxc == b)] / (maxc - minc)[~mask & (maxc == b)]
    h = (h / 6.0) % 1.0

    h = (h + hue_shift / 360.0) % 1.0

    i = (h * 6.0).astype(int)
    f = (h * 6.0) - i
    p = v * (1 - s)
    q = v * (1 - f * s)
    t = v * (1 - (1 - f) * s)

    i = i % 6
    r_new = np.choose(i, [v, q, p, p, t, v])
    g_new = np.choose(i, [t, v, v, q, p, p])
    b_new = np.choose(i, [p, p, t, v, v, q])

    rgb = np.stack([r_new, g_new, b_new], axis=-1)
    rgb = (rgb * 255).astype(np.uint8)

    new_surf = pygame.Surface(image.get_size(), flags=pygame.SRCALPHA)
    pygame.surfarray.blit_array(new_surf, rgb)
    new_surf.lock()
    pygame.surfarray.pixels_alpha(new_surf)[:] = alpha
    new_surf.unlock()
    return new_surf


@njit
def darken_array(arr, amount):
    return np.clip(arr * (1 - amount), 0, 255).astype(np.uint8)

@njit
def lighten_array(arr, amount):
    return np.clip(arr + (255 - arr) * amount, 0, 255).astype(np.uint8)



def darken_image(image, amount):
    rgb = pygame.surfarray.pixels3d(image).copy()
    alpha = pygame.surfarray.pixels_alpha(image).copy()

    darkened = np.clip(rgb * (1 - amount), 0, 255).astype(np.uint8)

    surface = pygame.Surface(image.get_size(), flags=pygame.SRCALPHA)
    pygame.surfarray.blit_array(surface, darkened)
    pygame.surfarray.pixels_alpha(surface)[:] = alpha
    return surface

def lighten_image(image, amount):
    rgb = pygame.surfarray.pixels3d(image).copy()
    alpha = pygame.surfarray.pixels_alpha(image).copy()

    lightened = np.clip(rgb + (255 - rgb) * amount, 0, 255).astype(np.uint8)

    surface = pygame.Surface(image.get_size(), flags=pygame.SRCALPHA)
    pygame.surfarray.blit_array(surface, lightened)
    pygame.surfarray.pixels_alpha(surface)[:] = alpha
    return surface
def adjust_brightness(image, amount):
    rgb = pygame.surfarray.pixels3d(image).copy().astype(np.int16)  # Prevent overflow
    alpha = pygame.surfarray.pixels_alpha(image).copy()

    if amount < 0:
        # Darken: multiply by (1 - abs(amount))
        factor = 1 + amount  # since amount is negative
        rgb = np.clip(rgb * factor, 0, 255)
    else:
        # Lighten: interpolate toward 255
        rgb = np.clip(rgb + (255 - rgb) * amount, 0, 255)

    rgb = rgb.astype(np.uint8)

    surface = pygame.Surface(image.get_size(), flags=pygame.SRCALPHA)
    pygame.surfarray.blit_array(surface, rgb)
    pygame.surfarray.pixels_alpha(surface)[:] = alpha
    return surface


def saturation(image, factor):
    # Convert surface to NumPy array (RGB)
    rgb_array = pygame.surfarray.array3d(image)
    rgb_array = np.transpose(rgb_array, (1, 0, 2))  # Pygame uses (width, height), OpenCV needs (height, width)

    # Convert to HSV
    hsv_array = cv2.cvtColor(rgb_array, cv2.COLOR_RGB2HSV).astype(np.float32)

    # Boost saturation (channel 1)
    hsv_array[:, :, 1] = np.clip(hsv_array[:, :, 1] * factor, 0, 255)

    # Convert back to RGB
    rgb_result = cv2.cvtColor(hsv_array.astype(np.uint8), cv2.COLOR_HSV2RGB)

    # Create new surface
    rgb_result = np.transpose(rgb_result, (1, 0, 2))  # Convert back to (width, height)
    result_surface = pygame.Surface(image.get_size(), pygame.SRCALPHA)
    pygame.surfarray.blit_array(result_surface, rgb_result)

    # Copy alpha channel
    alpha = pygame.surfarray.array_alpha(image)
    pygame.surfarray.pixels_alpha(result_surface)[:, :] = alpha

    return result_surface
bullet_images= [
            pygame.transform.scale(
                pygame.image.load(f'projectile_images/projectile{i}.WebP').convert_alpha(), (30, 30)
            )
            for i in range(1, 200)  # Update this range to match your actual number of bullet images
        ]


gunpack4 = bullet_images
class Player(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        
        self.flipped = False
        stickman = pygame.image.load('player_images/skin1.png').convert_alpha()
        
        self.image = pygame.transform.flip(pygame.transform.scale(stickman, (100, 100)),False,False)
        self.image_list = []
        self.image_list.append(self.image)
        self.attack_list = [1]
        self.weapon_classes = ['long_ranged','close_ranged','inventory']
        self.weapon_class = self.weapon_classes[0]
        self.materials_list = []
        self.materials_images_list = []
        
      
        
        
        
        
        
        
        self.selected_skin = 0
        self.image = self.image_list[self.selected_skin]
        self.flipped_image = pygame.transform.flip(self.image, True, False)
        
        self.rect = self.image.get_rect(center=(x, y))
        self.speed = 7
        self.guns = [
            pygame.transform.scale(
                pygame.image.load(f'gun_images/gun{i}.WebP').convert_alpha(), (50, 50)
            )
            for i in range(1, 37)  # Change to match your actual number of gun images
        ]
        
        self.close_range_weapons = [
            
        ]
        close_range_weapons_path = 'melee_weapons'
        for filename in os.listdir(close_range_weapons_path):
            if filename.lower().endswith('.webp'):
                close_range_weapons_path_full = os.path.join(close_range_weapons_path,filename)
                image = image = pygame.transform.scale(pygame.image.load(close_range_weapons_path_full).convert_alpha(),(50,50))
                self.close_range_weapons.append(image)
        
        
        
        
        
        print(len(self.guns))
        
        self.gunpack1 = []
        colors = [10,20,30,40,50,60,70,80,90,100,110,120,130,140,150,160,170,180,190,200,210,220,230,
                  240,250,260,270,280,290,300,310,320,330,340,350,360]
        for gun in self.guns:
            for c in colors:
                self.gunpack1.append(tint_image(gun,c))
        
        self.gunpack2 = [
            
            
        ]
        gunpack2_path = 'gun_images/gunpack2'
        for filename in os.listdir(gunpack2_path):
                if filename.lower().endswith('.png'):
                    gun2_image_path = os.path.join(gunpack2_path,filename)
                    image = pygame.transform.scale(pygame.image.load(gun2_image_path).convert(),(50,50))
                    self.gunpack2.append(image)
                    
        self.gunpack3 = []
                    
        gunpack3_path = 'gun_images/gunpack3'
        for filename in os.listdir(gunpack3_path):
                if filename.lower().endswith('.png'):
                    gun3_image_path = os.path.join(gunpack3_path,filename)
                    image = pygame.transform.scale(pygame.image.load(gun3_image_path).convert(),(50,50))
                    self.gunpack3.append(image)
                    
        self.gunpack4 = gunpack4
        self.gunpack5 = []
                    
        gunpack5_path = 'gun_images/gunpack5'
        for filename in os.listdir(gunpack5_path):
                if filename.lower().endswith('.png'):
                    gun5_image_path = os.path.join(gunpack5_path,filename)
                    image = pygame.transform.scale(pygame.image.load(gun5_image_path).convert(),(50,50))
                    self.gunpack5.append(image)
                    
        self.gunpack6 = []  
        gunpack6_path = 'gun_images/gunpack6'
        for filename in os.listdir(gunpack6_path):
                if filename.lower().endswith('.webp'):
                    gun6_image_path = os.path.join(gunpack6_path,filename)
                    image = pygame.transform.scale(pygame.image.load(gun6_image_path).convert(),(50,50))
                    self.gunpack6.append(image)
                    
        self.gunpack7 = []
        for gun in self.gunpack6:
            for c in colors:
                self.gunpack7.append(tint_image(gun,c))
                
        
        
                    
       
                    
        for gun in self.gunpack2 and self.gunpack3 and self.gunpack5 :
            gun.set_colorkey((0,0,0))
            
            
            
            
            
            
        
            
        
            
                    
        
                    
        
   
        
        
        self.selected_gun = 0
        self.selected_material_slot = 0
        self.inventory_cooldown = 0
        self.inventory_cooldown_limit = 10
        
        self.gun_cooldown = 0
        self.selected_closeweapon = 0
        self.closeweaponcooldown = 0
        self.selected_attack_list_index = 0
        self.selected_attack = self.attack_list[self.selected_attack_list_index]
        self.gun_cooldown_limit = 10
        self.closeweapon_cooldown_limit = 10
        self.skin_cooldown = 0
        self.skin_cooldown_limit = 5
        self.tint = 0
        self.light_shade = 0
        self.dark_shade = 0
        self.saturation = 1
        self.gun_materials = []
        
        
        
        
        
        
       
        self.skinpack1_alpha = [
            
        
                pygame.transform.scale(
                    pygame.image.load(
                        f'enemy images/player_images/skin{i}.png'
                    ).convert_alpha(),(50,70)
                )for i in range(2,266)]
        
        
        
        
       
        
        self.skinpack1 = []
        self.attack_change_cooldown = 0
        self.attack_change_cooldown_limit = 10
        
            
        self.altered_images =[]
        self.knife_materials = []
        
        self.skinpack1.extend(self.skinpack1_alpha)
        self.skinpack2 = [
            pygame.transform.scale(
                    pygame.image.load(
                        f'enemy images/special_enemy_t1_images/costume{i}.png'
                    ).convert_alpha(),(50,70)
                )for i in range(2,209)]
        self.skinpack3 = [
            
    
                pygame.transform.scale(
                    pygame.image.load(
                        f'enemy images/player_images/costume{i}.png'
                    ).convert_alpha(),(50,50)
                )for i in range(1,79)]
        self.skinpack4= [
                
            
            
        
                pygame.transform.scale(
                    pygame.image.load(
                        f'enemy images/hover_images/costume{i}.png'
                    ).convert_alpha(),(50,50)
                )for i in range(1,63)]
        self.skinpack5= [
                
            
            
        
                pygame.transform.scale(
                    pygame.image.load(
                        f'enemy images/droid_images/costume{i}.png'
                    ).convert_alpha(),(50,50)
                )for i in range(1,50)]
        self.skinpack6= [
                
            
            
        
                pygame.transform.scale(
                    pygame.image.load(
                        f'enemy images/glacier_images/costume{i}.png'
                    ).convert_alpha(),(50,50)
                )for i in range(1,19)]
        self.skinpack7= [
                
            
            
        
                pygame.transform.scale(
                    pygame.image.load(
                        f'special_skins/skinpack7/costume{i}.png'
                    ).convert_alpha(),(50,50)
                )for i in range(1,29)]
        self.skinpack8= [
                
            
            
        
                pygame.transform.scale(
                    pygame.image.load(
                        f'special_skins/skinpack8/costume{i}.png'
                    ).convert_alpha(),(50,50)
                )for i in range(1,9)]
        self.skinpack9= [
                
            
            
        
                pygame.transform.scale(
                    pygame.image.load(
                        f'special_skins/skinpack9/costume{i}.png'
                    ).convert_alpha(),(50,50)
                )for i in range(1,28)]
        
        
        
                
                    
                    
        
        

    def change_gun(self):
        if self.gun_cooldown == 0:
            self.selected_gun = (self.selected_gun + 1) % len(self.guns)
            self.gun_cooldown = self.gun_cooldown_limit
            
    def change_knife(self):
        if self.closeweaponcooldown == 0:
            self.selected_closeweapon = (self.selected_closeweapon +1)%len(self.close_range_weapons)
            self.closeweaponcooldown = self.closeweapon_cooldown_limit
            
    def change_inventory_slot(self):
        if len(self.materials_images_list) > 0:
            if self.inventory_cooldown == 0:
                self.selected_material_slot = (self.selected_material_slot + 1) % len(self.materials_images_list)
                self.inventory_cooldown = self.inventory_cooldown_limit
        else:
            self.selected_material_slot = 0  # Reset to avoid invalid index
            
    
    def change_attack(self):
        
        if self.attack_change_cooldown == 0:
            self.selected_attack_list_index = (self.selected_attack_list_index + 1) % len(self.attack_list)
            self.selected_attack = self.attack_list[self.selected_attack_list_index]
            self.attack_change_cooldown = self.attack_change_cooldown_limit
    


    def change_skin(self):
        if self.attack_change_cooldown == 0:
            self.selected_attack = (self.selected_gun + 1) % len(self.guns)
            self.gun_cooldown = self.attack_change_cooldown_limit
      
    
        if self.skin_cooldown == 0:                
            self.selected_skin = (self.selected_skin + 1) % len(self.image_list)
            self.tint = 0
            self.light_shade = 0
            self.image = self.image_list[self.selected_skin]
            self.flipped_image = pygame.transform.flip(self.image, True, False)
            self.skin_cooldown = self.skin_cooldown_limit

    def update_cooldown(self):
        if self.gun_cooldown > 0:
            self.gun_cooldown -= 1
        if self.skin_cooldown > 0:
            self.skin_cooldown -= 1
        if self.attack_change_cooldown >0:
            self.attack_change_cooldown -= 1
        if self.closeweaponcooldown > 0:
            self.closeweaponcooldown -= 1
        if self.inventory_cooldown > 0:
            self.inventory_cooldown -= 1

        
        
    def change_tint(self):
        if self.image != self.image_list[0] or self.image not in self.skinpack7:
            self.tint += 1
            if self.tint > 360:
                self.tint = 0
        else:
            self.tint = 0
    def brighten_shade(self):
        if self.image != self.image_list[0] or self.image not in self.skinpack7:
            
            self.light_shade += 0.01
    
        if self.light_shade >= 1:
            self.light_shade = 0
    def darken_shade(self):
        if self.image != self.image_list[0] or self.image not in self.skinpack7:
            
            self.light_shade -= 0.01
        if self.light_shade <= -1:
            self.light_shade = 0
    def higher_saturation(self):
        if self.image != self.image_list[0] or self.image not in self.skinpack7:
            self.saturation += 0.1
        if self.saturation > 25:
            self.saturation = 1
    def lower_saturation(self):
        if self.image != self.image_list[0] or self.image not in self.skinpack7:
            self.saturation -= 0.1
        if self.saturation < 1:
            self.saturation = 1
    def change_long_ranged(self):
        if self.weapon_class != self.weapon_classes[0]:
            
            self.weapon_class = self.weapon_classes[0]
    def change_close_ranged(self):
        if self.weapon_class != self.weapon_classes[1]:
            self.weapon_class = self.weapon_classes[1]
            
    def change_inventory(self):
        if self.weapon_class != self.weapon_classes[2]:
            self.weapon_class = self.weapon_classes[2]
            
    def craft(self):
        if not self.materials_list:
            return
        
        # Initialize material tracking lists if they don't exist
        if not hasattr(self, 'gun_materials'):
            self.gun_materials = [[] for _ in self.guns]
            self.knife_materials = [[] for _ in self.close_range_weapons]
        
        # Ensure material lists match current weapon counts
        gun_count = len(self.guns)
        knife_count = len(self.close_range_weapons)
        
        # Extend material lists if needed
        if len(self.gun_materials) < gun_count:
            self.gun_materials.extend([[] for _ in range(gun_count - len(self.gun_materials))])
        if len(self.knife_materials) < knife_count:
            self.knife_materials.extend([[] for _ in range(knife_count - len(self.knife_materials))])
        
        # Get material to use
        using_material = self.materials_list[self.selected_material_slot]
        
        # Generate random visual properties
        color = (random.randint(0, 255), random.randint(0, 255), random.randint(0, 255))
        shade = random.uniform(-0.99, 0.99)
        tint = random.uniform(1.00, 360.00)
        
        # Cache font creation (move to class initialization if possible)
        if not hasattr(self, '_craft_font'):
            self._craft_font = pygame.font.SysFont('Arial', 7)
        font = self._craft_font
        padding = 10
        
        # Cache original weapon images to avoid repeated copying
        if not hasattr(self, '_original_guns'):
            self._original_guns = [gun.copy() for gun in self.guns]
        if not hasattr(self, '_original_knives'):
            self._original_knives = [knife.copy() for knife in self.close_range_weapons]
        
        # Process guns with caching
        new_guns = []
        for i, original_gun in enumerate(self._original_guns):
            # Create modified weapon from cached original
            modified_weapon = tint_image(original_gun.copy(), tint)
            modified_weapon = adjust_brightness(modified_weapon, shade)
            
            # Add material
            self.gun_materials[i].append(using_material)
            
            # Render text
            combined_text = "+".join(self.gun_materials[i])
            text_surface = font.render(combined_text, True, color)
            
            # Position text
            text_y = modified_weapon.get_height() - text_surface.get_height() - padding
            modified_weapon.blit(text_surface, (padding, text_y))
            
            new_guns.append(modified_weapon)
        
        # Process knives with caching
        new_close_range_weapons = []
        for i, original_knife in enumerate(self._original_knives):
            # Create modified knife from cached original
            modified_knife = tint_image(original_knife.copy(), tint)
            modified_knife = adjust_brightness(modified_knife, shade)
            
            # Add material
            self.knife_materials[i].append(using_material)
            
            # Render text
            combined_text = "+".join(self.knife_materials[i])
            text_surface = font.render(combined_text, True, color)
            
            # Position text
            text_y = modified_knife.get_height() - text_surface.get_height() - padding
            modified_knife.blit(text_surface, (padding, text_y))
            
            new_close_range_weapons.append(modified_knife)
        
        # Consume material and update weapons
        self.materials_list.remove(using_material)
        self.guns.extend(new_guns)
        self.close_range_weapons.extend(new_close_range_weapons)  # Fixed the bug here
            
  

    
    def player_input(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_RIGHT]:
            self.rect.x += self.speed
            self.flipped = False
    
            
        if keys[pygame.K_LEFT]:
            self.rect.x -= self.speed

            self.flipped = True
        if keys[pygame.K_UP]:
            self.rect.y -= self.speed
        if keys[pygame.K_DOWN]:
            self.rect.y += self.speed
        if keys[pygame.K_1]:
            self.change_gun()
        if keys[pygame.K_3]:
            self.change_skin()
            self.guns
        
            self.image = self.image_list[self.selected_skin]
            self.flipped_image = pygame.transform.flip(self.image,True,False)
        if keys[pygame.K_4]:
            if self.image != self.image_list[0] or self.image not in self.skinpack7:
            
                self.change_tint()
            if self.image == self.image_list[0] or self.image in self.skinpack7:
                self.tint = 0
                
        if keys[pygame.K_5]:
            if self.image != self.image_list[0] or self.image not in self.skinpack7:
                self.brighten_shade()
            if self.image == self.image_list[0] or self.image in self.skinpack7:
                self.light_shade = 0
        if keys[pygame.K_6]:
            if self.image != self.image_list[0] or self.image not in self.skinpack7:
                self.darken_shade()
            if self.image == self.image_list[0] or self.image in self.skinpack7:
                self.light_shade =0
        if keys[pygame.K_7]:
            if self.image != self.image_list[0] or self.image not in self.skinpack7:
                self.higher_saturation()
            if self.image == self.image_list[0] or self.image in self.skinpack7:
                self.saturation =0
        if keys[pygame.K_8]:
            if self.image != self.image_list[0] or self.image not in self.skinpack7:
                self.lower_saturation()
            if self.image == self.image_list[0] or self.image in self.skinpack7:
                self.saturation = 0
        if keys[pygame.K_9]:
            self.change_attack()
        if keys[pygame.K_0]:
            self.change_long_ranged()
        if keys[pygame.K_MINUS]:
            self.change_close_ranged()
        if keys[pygame.K_EQUALS]:
            self.change_knife()
            
        if keys[pygame.K_w]:
            self.change_inventory()
            
        
        if keys[pygame.K_e]:
            if len(self.materials_images_list) == 0:
                pass
            else:
                
                self.change_inventory_slot()
        
        if keys[pygame.K_r]:
            if len(self.materials_images_list) == 0:
                pass
            else:
                self.craft()
                
                
                
                
                
        
            
        
            
        
       
            
        
      
        # Update global weapon ID
        global weapon_ID
        weapon_ID = self.selected_gun + 1

    def draw(self, surface):
        if self.image != self.image_list[0]:
            display_size = (50, 70)  # final size you want on screen
        else:
            display_size = (100,100)
        if self.weapon_class == self.weapon_classes[0]:
            
            if self.flipped is False:
                
                if self.image != self.image_list[0] or self.image not in self.skinpack7:
                    
                    scaled_image = pygame.transform.scale(self.image, display_size).convert_alpha()
                    scaled_image = saturation(tint_image(adjust_brightness(self.image,self.light_shade),self.tint),self.saturation)
                if self.image == self.image_list[0] or self.image in self.skinpack7:
                    scaled_image = pygame.transform.scale(self.image, display_size).convert_alpha()
                surface.blit(scaled_image, self.rect)
                gun_image = pygame.transform.flip(self.guns[self.selected_gun], False, False)
                gun_position = (self.rect.centerx - 5, self.rect.centery - 25)
                surface.blit(gun_image, gun_position)

            else:
                if self.image != self.image_list[0] or self.image not in self.skinpack7:
                    
                    scaled_flipped = pygame.transform.scale(self.flipped_image, display_size).convert_alpha()
                    scaled_flipped = saturation(tint_image(adjust_brightness(scaled_flipped,self.light_shade),self.tint),self.saturation)
                if self.image == self.image_list[0] or self.image in self.skinpack7:
                    scaled_flipped = pygame.transform.scale(self.flipped_image, display_size).convert_alpha()
                surface.blit(scaled_flipped, self.rect)
                gun_image = pygame.transform.flip(self.guns[self.selected_gun], True, False)
                gun_position = (self.rect.centerx - 40, self.rect.centery - 25)
                surface.blit(gun_image, gun_position)
        elif self.weapon_class == self.weapon_classes[1]:
            if self.flipped is False:
                
                if self.image != self.image_list[0] or self.image not in self.skinpack7:
                    
                    scaled_image = pygame.transform.scale(self.image, display_size).convert_alpha()
                    scaled_image = saturation(tint_image(adjust_brightness(self.image,self.light_shade),self.tint),self.saturation)
                if self.image == self.image_list[0] or self.image in self.skinpack7:
                    scaled_image = pygame.transform.scale(self.image, display_size).convert_alpha()
                surface.blit(scaled_image, self.rect)
                gun_image = pygame.transform.flip(self.close_range_weapons[self.selected_closeweapon], False, False)
                gun_position = (self.rect.centerx - 5, self.rect.centery - 25)
                surface.blit(gun_image, gun_position)
                
                

            else:
                if self.image != self.image_list[0] or self.image not in self.skinpack7:
                    
                    scaled_flipped = pygame.transform.scale(self.flipped_image, display_size).convert_alpha()
                    scaled_flipped = saturation(tint_image(adjust_brightness(scaled_flipped,self.light_shade),self.tint),self.saturation)
                if self.image == self.image_list[0] or self.image in self.skinpack7:
                    scaled_flipped = pygame.transform.scale(self.flipped_image, display_size).convert_alpha()
                surface.blit(scaled_flipped, self.rect)
                gun_image = pygame.transform.flip(self.close_range_weapons[self.selected_closeweapon], True, False)
                gun_position = (self.rect.centerx - 40, self.rect.centery - 25)
                surface.blit(gun_image, gun_position)
                
        elif self.weapon_class == self.weapon_classes[2]:
            if len(self.materials_images_list) > 0:
                
                if self.flipped is False:
                    
                    if self.image != self.image_list[0] or self.image not in self.skinpack7:
                        
                        scaled_image = pygame.transform.scale(self.image, display_size).convert_alpha()
                        scaled_image = saturation(tint_image(adjust_brightness(self.image,self.light_shade),self.tint),self.saturation)
                    if self.image == self.image_list[0] or self.image in self.skinpack7:
                        scaled_image = pygame.transform.scale(self.image, display_size).convert_alpha()
                    surface.blit(scaled_image, self.rect)
                    gun_image = pygame.transform.flip(self.materials_images_list[self.selected_material_slot], False, False)
                    gun_position = (self.rect.centerx - 5, self.rect.centery-5 )
                    surface.blit(gun_image, gun_position)
                    
                    

                else:
                    if self.image != self.image_list[0] or self.image not in self.skinpack7:
                        
                        scaled_flipped = pygame.transform.scale(self.flipped_image, display_size).convert_alpha()
                        scaled_flipped = saturation(tint_image(adjust_brightness(scaled_flipped,self.light_shade),self.tint),self.saturation)
                    if self.image == self.image_list[0] or self.image in self.skinpack7:
                        scaled_flipped = pygame.transform.scale(self.flipped_image, display_size).convert_alpha()
                    surface.blit(scaled_flipped, self.rect)
                    gun_image = pygame.transform.flip(self.materials_images_list[self.selected_material_slot], True, False)
                    gun_position = (self.rect.centerx - 20, self.rect.centery )
                    surface.blit(gun_image, gun_position)
                    
            else:
                if self.flipped is False:
                    
                    if self.image != self.image_list[0] or self.image not in self.skinpack7:
                        
                        scaled_image = pygame.transform.scale(self.image, display_size).convert_alpha()
                        scaled_image = saturation(tint_image(adjust_brightness(self.image,self.light_shade),self.tint),self.saturation)
                    if self.image == self.image_list[0] or self.image in self.skinpack7:
                        scaled_image = pygame.transform.scale(self.image, display_size).convert_alpha()
                    surface.blit(scaled_image, self.rect)
                   
                    

                else:
                    if self.image != self.image_list[0] or self.image not in self.skinpack7:
                        
                        scaled_flipped = pygame.transform.scale(self.flipped_image, display_size).convert_alpha()
                        scaled_flipped = saturation(tint_image(adjust_brightness(scaled_flipped,self.light_shade),self.tint),self.saturation)
                    if self.image == self.image_list[0] or self.image in self.skinpack7:
                        scaled_flipped = pygame.transform.scale(self.flipped_image, display_size).convert_alpha()
                    surface.blit(scaled_flipped, self.rect)
                    
            

        
    def border_check(self):
        if self.rect.right > SCREEN_WIDTH:
            self.rect.right = SCREEN_WIDTH
        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.bottom > SCREEN_HEIGHT:
            self.rect.bottom = SCREEN_HEIGHT
        if self.rect.top < 0:
            self.rect.top = 0