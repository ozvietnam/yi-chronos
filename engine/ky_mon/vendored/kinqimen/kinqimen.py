# -*- coding: utf-8 -*-
"""
Created on Thu Jan 16 09:49:35 2020
@author: kentang
"""
import re
import time
import itertools
from . import config

class Qimen:
    """奇門函數"""
    def __init__(self, year, month, day, hour, minute):
        self.year = year
        self.month = month
        self.day = day
        self.hour = hour
        self.minute = minute

    def year_yuen(self):
        """搵上中下元"""
        yuen_list = [(i * 60) + 4 for i in range(22,100)]
        three_yuen = itertools.cycle([i+"元甲子" for i in list("上中下")])
        for yuen in yuen_list:
            if self.year < yuen:
                break
            yuen1 = dict(zip(yuen_list, three_yuen)).get(yuen_list[yuen_list.index(yuen)-1])
            return [yuen1, yuen_list[yuen_list.index(yuen)-1]]
        return None

    def qimen_ju_day(self):
        """奇門局日"""
        ju_day_dict = {tuple(list("甲己")):"甲己日",
                       tuple(list("乙庚")):"乙庚日",
                       tuple(list("丙辛")):"丙辛日",
                       tuple(list("丁壬")):"丁壬日",
                       tuple(list("戊癸")):"戊癸日"}
        gz = config.gangzhi(self.year,
                            self.month,
                            self.day,
                            self.hour,
                            self.minute)
        try:
            find_d = config.multi_key_dict_get(ju_day_dict, gz[2][0])
        except TypeError:
            find_d = config.multi_key_dict_get(ju_day_dict, gz[2][1])
        return find_d
    #地盤
    def pan_earth(self, option):
        """時家奇門地盤設置, option 1:拆補 2:置閏"""
        chaibu = config.qimen_ju_name_chaibu(self.year,
                                             self.month,
                                             self.day,
                                             self.hour,
                                             self.minute)
        zhirun = config.qimen_ju_name_zhirun(self.year,
                                             self.month,
                                             self.day,
                                             self.hour,
                                             self.minute)
        qmju = {1:chaibu,2:zhirun}.get(option)
        return dict(zip(list(map(lambda x: dict(zip(config.cnumber, config.eight_gua)).get(x),
                                 config.new_list(config.cnumber, qmju[2]))),
                                {"陽遁":list("戊己庚辛壬癸丁丙乙"),
                                 "陰遁":list("戊乙丙丁癸壬辛庚己")}.get(qmju[0:2])))
    #地盤
    def pan_earth_minute(self):
        """刻家奇門地盤設置"""
        ke = config.qimen_ju_name_ke(self.year,
                                     self.month,
                                     self.day,
                                     self.hour,
                                     self.minute)
        return dict(zip(list(map(lambda x: dict(zip(config.cnumber, config.eight_gua)).get(x),
                        config.new_list(config.cnumber, ke[2]))),
                        {"陽遁":list("戊己庚辛壬癸丁丙乙"),
                         "陰遁":list("戊乙丙丁癸壬辛庚己")}.get(ke[0:2])))
    def pan_sky(self, option):
        sao = config.pan_star(self.year, self.month, self.day, self.hour, self.minute, option)[0]
        return config.thien_ban(self.pan_earth(option), sao)

    #天盤分
    def pan_sky_minute(self):
        """刻家奇門天盤設置"""
        sao = config.pan_star_minute(self.year, self.month, self.day, self.hour, self.minute)[0]
        return config.thien_ban(self.pan_earth_minute(), sao)
    #九宮長生十二神
    def _chengsun(self, sky, earth, gan):
        can_cua_chi = dict(zip(config.di_zhi, "癸己甲乙戊丙丁己庚辛戊壬"))
        luck = {can_cua_chi[chi]: v for chi, v in config.find_shier_luck(gan).items()}
        return {ten: {k: {v: luck.get(v)} for k, v in ban.items()} for ten, ban in (("天盤", sky), ("地盤", earth))}

    def _gangzhi(self):
        return config.gangzhi(self.year, self.month, self.day, self.hour, self.minute)

    def gong_chengsun(self, option):
        return self._chengsun(self.pan_sky(option), self.pan_earth(option), self._gangzhi()[2][0])

    def gong_chengsun_minute(self):
        return self._chengsun(self.pan_sky_minute(), self.pan_earth_minute(), self._gangzhi()[3][0])

    def pan(self, option):#1拆補 #2置閏
        """時家奇門起盤綜合, option 1:拆補 2:置閏"""
        gz = config.gangzhi(self.year,
                            self.month,
                            self.day,
                            self.hour,
                            self.minute)
        gzd = "{}年{}月{}日{}時".format(gz[0], gz[1], gz[2], gz[3])
        qmju = {1:config.qimen_ju_name_chaibu(self.year,
                                              self.month,
                                              self.day,
                                              self.hour,
                                              self.minute),
                2:config.qimen_ju_name_zhirun(self.year,
                                              self.month,
                                              self.day,
                                              self.hour,
                                              self.minute)}.get(option)
        shunhead = config.shun(gz[2])
        shunkong = config.daykong_shikong(self.year,
                                          self.month,
                                          self.day,
                                          self.hour,
                                          self.minute)
        paiju = qmju
        j_q = config.jq(self.year,
                        self.month,
                        self.day,
                        self.hour,
                        self.minute)
        zfzs = config.zhifu_n_zhishi(self.year,
                                     self.month,
                                     self.day,
                                     self.hour,
                                     self.minute,
                                     option)
        pan_star_result = config.pan_star(self.year,
                                          self.month,
                                          self.day,
                                          self.hour,
                                          self.minute,
                                          option)
        star = pan_star_result[0]
        door = config.pan_door(self.year,
                               self.month,
                               self.day,
                               self.hour,
                               self.minute,
                               option)
        god = config.pan_god(self.year,
                             self.month,
                             self.day,
                             self.hour,
                             self.minute,
                             option)
        return {
            "排盤方式":{1:"拆補", 2:"置閏"}.get(option),
            "干支": gzd,
            "旬首": shunhead,
            "旬空": shunkong,
            "局日": self.qimen_ju_day(),
            "排局": paiju,
            "節氣": j_q,
            "值符值使": zfzs,
            "天乙": self.tianyi(option),
            "天盤": self.pan_sky(option),
            "地盤": self.pan_earth(option),
            "門": door,
            "星": star,
            "神": god,
            "馬星": {
                "天馬": self.moonhorse(),
                "丁馬": self.dinhorse(),
                "驛馬": self.hourhorse()
            },
            "長生運": self.gong_chengsun(option)}

    def pan_minute(self):
        """刻家奇門起盤綜合: cả bàn dùng MỘT cục, cục theo khắc (YI-Chronos, ADR-0039)"""
        luc = (self.year, self.month, self.day, self.hour, self.minute)
        gz = self._gangzhi()
        zfzs = config.zhifu_n_zhishi_ke(*luc)
        return {
            "排盤方式": "刻家",
            "干支": "{}年{}月{}日{}時{}分".format(*gz),
            "旬首": config.shun(gz[3]),
            "旬空": config.hourkong_minutekong(*luc),
            "局日": self.qimen_ju_day(),
            "排局": config.qimen_ju_name_ke(*luc),
            "節氣": config.jq(*luc),
            "值符值使": zfzs,
            "天乙": dict(zip(config.eight_gua, "蓬芮沖輔禽心柱任英")).get(zfzs["值符星宮"][1]),
            "天盤": self.pan_sky_minute(),
            "地盤": self.pan_earth_minute(),
            "門": config.pan_door_minute(*luc),
            "星": config.pan_star_minute(*luc)[0],
            "神": config.pan_god_minute(*luc),
            "馬星": {
                "天馬": self.moonhorse(),
                "丁馬": self.dinhorse(),
                "驛馬": self.hourhorse()
            },
            "長生運": self.gong_chengsun_minute()}

    def pan_html(self, option):
        """時家奇門html, option 1:拆補 2:置閏"""
        god = config.pan_god(self.year,
                             self.month,
                             self.day,
                             self.hour,
                             self.minute,
                             option)
        door = config.pan_door(self.year,
                               self.month,
                               self.day,
                               self.hour,
                               self.minute,
                               option)
        star = config.pan_star(self.year,
                               self.month,
                               self.day,
                               self.hour,
                               self.minute,
                               option)[0]
        sky = self.pan_sky(option)
        earth = self.pan_earth(option)
        a = ''' <div class="container"><table style="width:100%"><tr>''' + \
            "".join(['''<td align="center">''' +
                     sky.get(i) +
                     god.get(i) +
                     door.get(i) +
                     "<br>" +
                     earth.get(i) +
                     star.get(i) +
                     i + '''</td>''' for i in list("巽離坤")]) + "</tr>"
        b = ['''<td align="center">''' +
             sky.get(i) +
             god.get(i) +
             door.get(i) +
             "<br>" +
             earth.get(i) +
             star.get(i) +
             i + '''</td>''' for i in list("震兌")]
        c = '''<tr>''' + b[0] + '''<td><br><br></td>''' + b[1] + '''</tr>'''
        d = "<tr>" + \
            "".join(['''<td align="center">''' +
                     sky.get(i) +
                     god.get(i) +
                     door.get(i) +
                     "<br>" +
                     earth.get(i) +
                     star.get(i) +
                     i + '''</td>''' for i in list("艮坎乾")]) + "</tr></table></div>"
        return a + "".join(b) + c + d

    def ypan(self):
        kok = {"上元甲子":"陰一局",
               "中元甲子":"陰四局",
               "下元甲子":"陰七局"}.get(self.year_yuen()[0])
        return kok

    def gpan(self):
        j_q = config.jq(self.year,
                        self.month,
                        self.day,
                        self.hour,
                        self.minute)
        start_jia = config.jiazi()[0::10]
        dgz = config.gangzhi(self.year,
                             self.month,
                             self.day,
                             self.hour,
                             self.minute)[2]
        dd = [tuple(config.new_list(config.jiazi(), i)[0:10]) for i in start_jia]
        shun = config.multi_key_dict_get(dict(zip(dd, start_jia)), dgz)
        yy = {"冬至":"陽遁", "夏至":"陰遁"}.get(config.multi_key_dict_get(
            {tuple(config.jieqi_name[0:12]):"冬至",
             tuple(config.jieqi_name[12:24]):"夏至"},j_q))
        dh_doors = {"冬至": "艮離坎坤震巽", "夏至":"坤離巽坤離兌"}
        gong = dict(zip(start_jia, dh_doors.get(config.multi_key_dict_get(
            {tuple(config.jieqi_name[0:12]):"冬至",
             tuple(config.jieqi_name[12:24]):"夏至"}, j_q
            )))).get(shun)
        triple_list = list(map(lambda x: x + x + x, list(range(0,21))))
        b = []
        for i in range(0, len(triple_list)):
            try:
                a = tuple(config.jiazi()[triple_list[i]: triple_list[i+1]])
                b.append(a)
            except IndexError:
                pass
        g =[]
        close_ten_day = config.new_list(config.jiazi(), shun)[0:10]
        a_gong = config.new_list(list(reversed(config.eight_gua)), gong)
        r_gua = list(reversed(config.eight_gua))
        new_dict = {**dict(zip(close_ten_day,config.new_list(r_gua, gong))),
                    **{close_ten_day[-1]:a_gong[0]}}
        new_dict_r = {**dict(zip(close_ten_day, config.new_list(config.eight_gua, gong))),
                    **{close_ten_day[-1]:a_gong[0]}}
        ying = dict(zip(config.new_list(config.eight_gua,new_dict.get(dgz)), config.golen_d))
        yang = dict(zip(config.new_list(config.eight_gua,new_dict_r.get(dgz)), config.golen_d))
        for i in list("坎坤震巽乾兌艮離"):
            yy_gua = {"陰遁":list(reversed(config.clockwise_eightgua)),
                      "陽遁":config.clockwise_eightgua}
            c = dict(zip(config.new_list(yy_gua.get(yy), i), config.door_r))
            g.append(c)
        ddd = config.multi_key_dict_get(dict(zip(b, itertools.cycle(g))), dgz)
        return {"局": yy+dgz+"日",
                "鶴神": self.crane_god().get(dgz),
                "星": {"陰遁":ying ,"陽遁":yang}.get(yy),
                "門": {**ddd, 
                      **{"中":""}},
                "神": config.getgtw().get(dgz[0])}
    #鶴神
    def crane_god(self):
        d = list("巽離坤兌乾坎天艮震")
        dd = [6,5,6,5,6,5,16,6,5]
        newc_list = list(map(lambda i:[d[i][:5]]*dd[i],list(range(0,8))))
        return dict(zip(config.new_list(config.jiazi(), "庚申"), newc_list))

    def gpan_html(self):
        gpan_data = self.gpan()
        door = gpan_data.get("門")
        star = gpan_data.get("星")
        html_output = '''<div class="container"><table style="width:100%"><tr>'''
        html_output += ''.join([
            f'''<td align="center">{star[i]}<br>{door[i]}{i}</td>''' for i in "巽離坤"
        ])
        html_output += "</tr><tr>"
        html_output += ''.join([
            f'''<td align="center">{star[i]}<br>{door[i]}{i}</td>''' for i in "震中兌"
        ])
        html_output += "</tr><tr>"
        html_output += ''.join([
            f'''<td align="center">{star[i]}<br>{door[i]}{i}</td>''' for i in "艮坎乾"
        ])
        html_output += "</tr></table></div>"
        return html_output
    #天乙
    def tianyi(self, option):
        zhifu_n_zhishi= config.zhifu_n_zhishi(self.year,
                                              self.month,
                                              self.day,
                                              self.hour,
                                              self.minute,
                                              option)
        zhifu_dict = dict(zip(config.eight_gua, list("蓬芮沖輔禽心柱任英")))
        try:
            star_location = zhifu_dict.get(zhifu_n_zhishi.get("值符星宮")[1])
        except IndexError:
            star_location = "禽"
        return star_location
    #丁馬
    def dinhorse(self):
        gz = config.gangzhi(self.year,
                                 self.month,
                                 self.day,
                                 self.hour,
                                 self.minute)
        tg = re.findall("..","甲子甲戌甲申甲午甲辰甲寅")
        new_dict = dict(zip(tg, list("卯丑亥酉未巳")))
        new = config.multi_key_dict_get(config.liujiashun_dict(), gz[2])
        return config.multi_key_dict_get(new_dict, new)
    #天馬
    def moonhorse(self):
        Gangzhi = config.gangzhi(self.year,
                                 self.month,
                                 self.day,
                                 self.hour,
                                 self.minute)
        tg = re.findall("..","寅申卯酉辰戌巳亥午子丑未")
        new = list(map(lambda i:tuple(i), tg))
        new_dict = dict(zip(new, list("午申戌子寅辰")))
        return config.multi_key_dict_get(new_dict, Gangzhi[2][1])
    #驛馬星
    def hourhorse(self):
        Gangzhi = config.gangzhi(self.year,
                                 self.month,
                                 self.day,
                                 self.hour,
                                 self.minute)
        tg = re.findall("...","申子辰寅午戌亥卯未巳酉丑")
        new = list(map(lambda i:tuple(i), tg))
        new_dict = dict(zip(new, list("寅申巳亥")))
        return config.multi_key_dict_get(new_dict, Gangzhi[3][1])

    def overall(self, option):
        """整體奇門起盤綜合, option 1:拆補 2:置閏"""
        return {"金函玉鏡(日家奇門)": self.gpan(),
                "時家奇門": self.pan(option),
                "刻家奇門":self.pan_minute()}

if __name__ == '__main__':
    tic = time.perf_counter()
    qtext = Qimen(2024,5,12,23,7).pan(2)
    q = list("巽離坤震兌艮坎乾")
    a = [qtext.get("天盤").get(i) for i in q]
    print(a)

    #print(Qimen(2024,2,2,4,15).pan_earth(2))
    #print(Qimen(2024,2,2,4,15).pan_earth(2))
    toc = time.perf_counter()
    print(f"{toc - tic:0.4f} seconds")
