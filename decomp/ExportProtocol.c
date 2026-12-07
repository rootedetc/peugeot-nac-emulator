// decompiled from: ExportProtocol arch=ARM/little/32/v8
//==== _init @ 00009394 size=12

int _init(EVP_PKEY_CTX *ctx)

{
  int iVar1;
  
  iVar1 = FUN_0000be68();
  return iVar1;
}



//==== FUN_000095c4 @ 000095c4 size=9972

undefined4 FUN_000095c4(int param_1,int param_2)

{
  byte bVar1;
  undefined4 uVar2;
  sem_t *__sem;
  undefined3 uVar3;
  char cVar4;
  int iVar5;
  char *pcVar6;
  int iVar7;
  void *pvVar8;
  undefined **ppuVar9;
  int *piVar10;
  int iVar11;
  char *pcVar12;
  int iVar13;
  char *pcVar14;
  int iVar15;
  char *pcVar16;
  char *pcVar17;
  char *pcVar18;
  uint uVar19;
  byte *pbVar20;
  undefined **ppuVar21;
  undefined4 *puVar22;
  char *pcVar23;
  undefined **ppuVar24;
  bool bVar25;
  uint uVar26;
  char *pcVar27;
  char local_cd0 [1024];
  char *local_8d0;
  char *local_8cc;
  char *local_8c8;
  char *local_8c4;
  undefined4 *local_8c0;
  char *local_8bc;
  char *local_8b8;
  char *local_8b4;
  char *local_8b0;
  undefined4 *local_8ac;
  undefined1 *local_8a8;
  char *local_8a4;
  undefined **local_8a0;
  char *local_89c;
  sem_t *local_898;
  undefined6 *local_894;
  undefined **local_890;
  int *local_88c;
  char **local_888;
  undefined **local_884;
  int *local_880;
  char *local_87c;
  undefined4 *local_878;
  char *local_874;
  char *local_870;
  sem_t *local_86c;
  char *local_868;
  char *local_864;
  uint local_860;
  char *local_85c;
  ushort local_852;
  pthread_t pStack_850;
  uint local_84c;
  char *local_848;
  uint local_844;
  undefined1 local_840 [2];
  undefined2 uStack_83e;
  undefined4 local_83c;
  undefined4 local_838;
  uint local_834;
  undefined4 local_830;
  uint local_82c;
  uint local_828;
  undefined1 local_824;
  undefined1 local_823;
  undefined1 local_822;
  undefined1 local_821;
  uint local_820;
  undefined4 local_81c;
  uint local_818;
  uint local_814;
  undefined1 local_810;
  undefined1 local_80f;
  undefined1 local_80e;
  undefined1 local_80d;
  uint local_80c;
  undefined4 local_808;
  uint local_804;
  uint local_800;
  undefined1 local_7fc;
  undefined1 local_7fb;
  undefined1 local_7fa;
  undefined1 local_7f9;
  uint local_7f8;
  undefined4 local_7f4;
  uint local_7f0;
  uint local_7ec;
  undefined1 local_7e8;
  undefined1 local_7e7;
  undefined1 local_7e6;
  undefined1 local_7e5;
  uint local_7e4;
  undefined4 local_7e0;
  uint local_7dc;
  uint local_7d8;
  undefined1 local_7d4;
  undefined1 local_7d3;
  undefined1 local_7d2;
  undefined1 local_7d1;
  uint local_7d0;
  undefined4 local_7cc;
  uint local_7c8;
  uint local_7c4;
  undefined1 local_7c0;
  undefined1 local_7bf;
  undefined1 local_7be;
  undefined1 local_7bd;
  uint local_7bc;
  undefined4 local_7b8;
  uint local_7b4;
  uint local_7b0;
  undefined1 local_7ac;
  undefined1 local_7ab;
  undefined1 local_7aa;
  undefined1 local_7a9;
  uint local_7a8;
  undefined4 local_7a4;
  uint local_7a0;
  uint local_79c;
  undefined1 local_798;
  undefined1 local_797;
  undefined1 local_796;
  undefined1 local_795;
  uint local_794;
  undefined4 local_790;
  uint local_78c;
  uint local_788;
  undefined1 local_784;
  undefined1 local_783;
  undefined1 local_782;
  undefined1 local_781;
  uint local_780;
  undefined4 local_77c;
  uint local_778;
  uint local_774;
  undefined1 local_770;
  undefined1 local_76f;
  undefined1 local_76e;
  undefined1 local_76d;
  undefined4 local_76c;
  undefined4 local_768;
  uint local_764;
  uint local_760;
  undefined1 local_75c;
  undefined1 local_75b;
  undefined1 local_75a;
  undefined1 local_759;
  uint local_758;
  undefined4 local_754;
  uint local_750;
  uint local_74c;
  undefined1 local_748;
  undefined1 local_747;
  undefined1 local_746;
  undefined1 local_745;
  uint local_744;
  undefined4 local_740;
  uint local_73c;
  uint local_738;
  undefined1 local_734;
  undefined1 local_733;
  undefined1 local_732;
  undefined1 local_731;
  uint local_730;
  undefined4 local_72c;
  uint local_728;
  uint local_724;
  undefined1 local_720;
  undefined1 local_71f;
  undefined1 local_71e;
  undefined1 local_71d;
  uint local_71c;
  undefined4 local_718;
  uint local_714;
  uint local_710;
  undefined1 local_70c;
  undefined1 local_70b;
  undefined1 local_70a;
  undefined1 local_709;
  uint local_708;
  undefined4 local_704;
  uint local_700;
  uint local_6fc;
  undefined1 local_6f8;
  undefined1 local_6f7;
  undefined1 local_6f6;
  undefined1 local_6f5;
  uint local_6f4;
  uint local_6f0;
  uint local_6ec;
  uint local_6e8;
  uint local_6e4;
  undefined4 local_6e0;
  uint local_6dc;
  uint local_6d8;
  uint local_6d4;
  uint local_6d0;
  uint local_6cc;
  uint local_6c8;
  
  dlt_check_library_version(&DAT_00011cc8,&DAT_00011ccc);
  dlt_register_app(&DAT_00011cd0,"Export component protocol");
  ppuVar24 = &__DT_PLTGOT;
  local_874 = protocol_dlt_ctxt;
  dlt_register_context(protocol_dlt_ctxt,&DAT_00011cd0,"Export Protocol");
  if ((1 < param_1) && (iVar5 = strcmp("writeintmp",*(char **)(param_2 + 4)), iVar5 == 0)) {
    if ((*(char **)(local_874 + 8) != (char *)0x0) && ('\x03' < **(char **)(local_874 + 8))) {
      iVar5 = dlt_user_log_write_start(local_874,local_840,4);
      if (0 < iVar5) {
        dlt_user_log_write_string(local_840,"Started in test mode. Will save data frames in /tmp");
        dlt_user_log_write_finish(local_840);
      }
    }
    write_in_tmp = 1;
    if ((param_1 != 2) && (iVar5 = strcmp("nodnhack",*(char **)(param_2 + 8)), iVar5 == 0)) {
      if ((*(char **)(local_874 + 8) != (char *)0x0) && ('\x03' < **(char **)(local_874 + 8))) {
        iVar5 = dlt_user_log_write_start(local_874,local_840,4);
        if (0 < iVar5) {
          dlt_user_log_write_string(local_840,"Started in test mode. No ack is expected from DNH");
          dlt_user_log_write_finish(local_840);
        }
      }
      no_dnh_ack = 1;
    }
  }
  if ((*(char **)(local_874 + 8) != (char *)0x0) && ('\x03' < **(char **)(local_874 + 8))) {
    iVar5 = dlt_user_log_write_start(local_874,local_840,4);
    if (0 < iVar5) {
      dlt_user_log_write_string(local_840,"Export protocol: APP STARTED..");
      dlt_user_log_write_finish(local_840);
    }
  }
  DAT_0001a6a0 = open("/dev/fb2",2);
  if (DAT_0001a6a0 < 0) {
    piVar10 = __errno_location();
    if (*piVar10 == 2) {
      if ((*(char **)(local_874 + 8) != (char *)0x0) && ('\x03' < **(char **)(local_874 + 8))) {
        iVar5 = dlt_user_log_write_start(local_874,local_840,4);
        if (0 < iVar5) {
          dlt_user_log_write_string(local_840,"No device. Exit with success");
          dlt_user_log_write_finish(local_840);
        }
      }
                    /* WARNING: Subroutine does not return */
      exit(0);
    }
    if ((*(char **)(local_874 + 8) != (char *)0x0) && ('\x01' < **(char **)(local_874 + 8))) {
      iVar5 = dlt_user_log_write_start(local_874,local_840,2);
      if (0 < iVar5) {
        dlt_user_log_write_string(local_840,"Open not done:");
        dlt_user_log_write_int32(local_840,*piVar10);
        dlt_user_log_write_finish(local_840);
      }
    }
  }
  else if ((*(char **)(local_874 + 8) != (char *)0x0) && ('\x03' < **(char **)(local_874 + 8))) {
    iVar5 = dlt_user_log_write_start(local_874,local_840,4);
    if (0 < iVar5) {
      dlt_user_log_write_string(local_840,"Open done");
      dlt_user_log_write_finish(local_840);
    }
  }
  FUN_0000cfdc(ch_info_media);
  local_880 = (int *)&media_lvds;
  media_lvds._0_4_ = ch_info_media._4_4_;
  FUN_0000cfdc(ch_info_phone);
  local_88c = (int *)&phone_lvds;
  phone_lvds._0_4_ = ch_info_phone._4_4_;
  FUN_0000cfdc(ch_info_nav);
  uVar2 = ch_info_nav._4_4_;
  local_85c = (char *)ch_info_nav._4_4_;
  local_894 = &nav_lvds;
  nav_lvds._0_4_ = ch_info_nav._4_4_;
  if (((ch_info_nav._4_4_ != 0) && (iVar5 = *local_88c, iVar5 != 0)) &&
     (iVar11 = *local_880, iVar11 != 0)) {
    uVar26 = iVar11 + 7;
    pcVar6 = (char *)(iVar11 + 0x16);
    local_83c = (undefined1 *)(uVar26 >> 0x18);
    local_82c = (iVar11 + 0x41ee6U) * 0x100 | 2;
    iVar15 = 1;
    local_828 = iVar11 + 0x41ee6U >> 0x18;
    local_822 = 4;
    *(undefined1 *)(local_880 + 1) = 1;
    local_821 = (char)(iVar11 + 0x41ef5U);
    *(undefined1 *)(local_88c + 1) = 1;
    local_864 = pcVar6;
    nav_lvds._4_1_ = 1;
    _local_840 = uVar26 * 0x100 | 1;
    local_838 = CONCAT13((char)pcVar6,0x30000);
    local_834 = (uint)pcVar6 >> 8;
    local_830 = 0;
    local_824 = 0;
    local_823 = 0;
    local_820 = iVar11 + 0x41ef5U >> 8;
    local_80d = (char)(iVar11 + 0x83dd4U);
    local_814 = iVar11 + 0x83dc5U >> 0x18;
    local_804 = (iVar11 + 0x83de3U) * 0x100 | 7;
    local_800 = iVar11 + 0x83de3U >> 0x18;
    local_7f9 = (char)(iVar11 + 0x83df3U);
    local_818 = (iVar11 + 0x83dc5U) * 0x100 | 5;
    local_7fa = 8;
    local_80e = 6;
    local_81c = 0;
    local_810 = 0;
    local_80f = 0;
    local_7fc = 0;
    local_7fb = 1;
    local_80c = iVar11 + 0x83dd4U >> 8;
    local_7f8 = iVar11 + 0x83df3U >> 8;
    local_808 = 0;
    local_7f4 = 0x1000000;
    local_7ec = iVar11 + 0x83e03U >> 0x18;
    local_7d8 = iVar11 + 0x83e83U >> 0x18;
    local_7dc = (iVar11 + 0x83e83U) * 0x100 | 0x11;
    local_7d1 = (char)(iVar11 + 0x83ec3U);
    local_7e5 = (char)(iVar11 + 0x83e43U);
    local_7f0 = (iVar11 + 0x83e03U) * 0x100 | 9;
    local_7e6 = 0x10;
    local_7c8 = (iVar11 + 0x83f03U) * 0x100 | 0x15;
    local_7e8 = 0;
    local_7d2 = 0x12;
    local_7e7 = 0;
    local_7d4 = 0;
    local_7d3 = 0;
    local_7e4 = iVar11 + 0x83e43U >> 8;
    local_7d0 = iVar11 + 0x83ec3U >> 8;
    local_7e0 = 0;
    local_7cc = 0;
    local_7c4 = iVar11 + 0x83f03U >> 0x18;
    local_7a9 = (char)(iVar11 + 0xc5e22U);
    local_7b0 = iVar11 + 0xc5e13U >> 0x18;
    local_7bd = (char)(iVar11 + 0xc5dd3U);
    local_7b4 = (iVar11 + 0xc5e13U) * 0x100 | 0x19;
    local_7a0 = (iVar11 + 0xc5e31U) * 0x100 | 0x21;
    local_7be = 0x34;
    local_7aa = 0x20;
    local_774 = iVar11 + 0x107d2eU >> 0x18;
    local_79c = iVar11 + 0xc5e31U >> 0x18;
    local_7c0 = 0;
    local_7bf = 0;
    local_7ac = 0;
    local_7ab = 0;
    local_7bc = iVar11 + 0xc5dd3U >> 8;
    local_7a8 = iVar11 + 0xc5e22U >> 8;
    local_7b8 = 0;
    local_7a4 = 0;
    local_781 = (char)(iVar11 + 0x107d1fU);
    local_795 = (char)(iVar11 + 0xc5e40U);
    local_778 = (iVar11 + 0x107d2eU) * 0x100 | 0x35;
    local_788 = iVar11 + 0xc5e4fU >> 0x18;
    local_78c = (iVar11 + 0xc5e4fU) * 0x100 | 0x23;
    local_796 = 0x22;
    local_868 = (char *)(iVar5 + 0x41fd7);
    local_782 = 0x24;
    local_798 = 0;
    local_797 = 0;
    local_784 = 0;
    local_783 = 0;
    local_770 = 0;
    local_780 = iVar11 + 0x107d1fU >> 8;
    local_794 = iVar11 + 0xc5e40U >> 8;
    local_790 = 0;
    local_77c = 0;
    local_76f = 0;
    local_75c = 0;
    local_75b = 0;
    local_74c = iVar5 + 0x41f57U >> 0x18;
    local_760 = iVar5 + 0x41ed7U >> 0x18;
    local_764 = (iVar5 + 0x41ed7U) * 0x100 | 0x26;
    uVar19 = iVar5 + 7;
    local_759 = (char)(iVar5 + 0x41f17U);
    local_750 = (iVar5 + 0x41f57U) * 0x100 | 0x28;
    local_75a = 0x27;
    local_746 = 0x29;
    local_76e = 0x25;
    local_738 = (uint)local_868 >> 0x18;
    local_745 = (char)(iVar5 + 0x41f97U);
    local_748 = 0;
    local_747 = 0;
    local_758 = iVar5 + 0x41f17U >> 8;
    local_76d = (char)uVar19;
    local_76c = uVar19 >> 8;
    local_768 = 0;
    local_754 = 0;
    local_734 = 0;
    local_731 = (char)(iVar5 + 0x41fe6U);
    local_73c = (int)local_868 * 0x100 | 0x30;
    local_728 = (iVar5 + 0x41ff5U) * 0x100 | 0x32;
    local_71d = (char)(iVar5 + 0x42004U);
    local_71e = 0x44;
    local_724 = iVar5 + 0x41ff5U >> 0x18;
    local_732 = 0x31;
    local_710 = iVar5 + 0x83ed4U >> 0x18;
    local_733 = 0;
    local_714 = (iVar5 + 0x83ed4U) * 0x100 | 0x43;
    local_86c = (sem_t *)(local_708 & 0xff000000);
    local_720 = 0;
    local_71f = 0;
    local_744 = iVar5 + 0x41f97U >> 8;
    local_730 = iVar5 + 0x41fe6U >> 8;
    local_740 = 0;
    local_72c = 0;
    local_71c = iVar5 + 0x42004U >> 8;
    local_709 = (char)(iVar5 + 0x83f14U);
    local_6f5 = (char)(iVar5 + 0x83f94U);
    local_860 = uVar2 + 7;
    local_6fc = iVar5 + 0x83f54U >> 0x18;
    local_700 = (iVar5 + 0x83f54U) * 0x100 | 0x36;
    local_70a = 0x38;
    local_6f6 = 0x37;
    local_6d4 = uVar2 + 0x83da7 >> 0x18;
    local_70c = 0;
    local_70b = 0;
    local_6f8 = 0;
    local_6f7 = 0;
    local_708 = iVar5 + 0x83f14U >> 8;
    local_6f4 = iVar5 + 0x83f94U >> 8;
    local_718 = 0;
    local_704 = 0;
    local_6d8 = (uVar2 + 0x83da7) * 0x100 | 0x41;
    local_6e8 = local_860 >> 0x18;
    local_6f0 = 0;
    local_6e0 = uVar2 + 0x41ed7 >> 8;
    local_6cc = uVar2 + 0xc5c77 >> 8;
    local_6ec = local_860 * 0x100 | 0x39;
    local_6dc = 0;
    local_6e4 = CONCAT13((char)(uVar2 + 0x41ed7),0x400000);
    local_6c8 = 0;
    local_6d0 = CONCAT13((char)(uVar2 + 0xc5c77),0x420000);
    while( true ) {
      iVar13 = iVar15 + -1;
      iVar7 = (int)pcVar6 - uVar26;
      iVar15 = iVar15 + 1;
      iVar13 = iVar13 * 10;
      local_840[iVar13 + 5] = (char)iVar7;
      *(short *)(local_840 + iVar13 + 6) = (short)((uint)iVar7 >> 8);
      local_840[iVar13 + 8] = (char)((uint)iVar7 >> 0x18);
      if (iVar15 == 0x15) break;
      pcVar6 = *(char **)(local_840 + iVar15 * 10 + 1);
    }
    iVar13 = 0;
    local_770 = 0;
    iVar15 = 0;
    while( true ) {
      iVar15 = iVar15 + iVar13;
      iVar13 = iVar13 + 1;
      iVar15 = iVar15 * 2;
      iVar7 = uVar26 + (int)(uVar26 - iVar11) / 3;
      local_840[iVar15 + 1] = (char)iVar7;
      *(short *)(local_840 + iVar15 + 2) = (short)((uint)iVar7 >> 8);
      local_840[iVar15 + 4] = (char)((uint)iVar7 >> 0x18);
      if (iVar13 == 0x15) break;
      iVar15 = iVar13 * 4;
      uVar26 = *(uint *)(local_840 + iVar13 * 10 + 1);
    }
    pcVar6 = local_840;
    memcpy(&DAT_0001a778,pcVar6,0xd2);
    iVar11 = 0x16;
    do {
      iVar13 = iVar11 + 1;
      iVar15 = (iVar11 + -1) * 10;
      iVar11 = *(int *)(local_840 + iVar11 * 10 + 1) - uVar19;
      local_840[iVar15 + 5] = (char)iVar11;
      *(short *)(local_840 + iVar15 + 6) = (short)((uint)iVar11 >> 8);
      local_840[iVar15 + 8] = (char)((uint)iVar11 >> 0x18);
      iVar11 = iVar13;
    } while (iVar13 != 0x22);
    local_6f4 = local_6f4 & 0xffffff;
    local_6f0 = local_6f0 & 0xff000000;
    iVar11 = 0x15;
    do {
      iVar13 = iVar11 + 1;
      iVar11 = iVar11 * 10;
      iVar15 = *(int *)(local_840 + iVar11 + 1) + (*(int *)(local_840 + iVar11 + 1) - iVar5) / 3;
      local_840[iVar11 + 1] = (char)iVar15;
      *(short *)(local_840 + iVar11 + 2) = (short)((uint)iVar15 >> 8);
      local_840[iVar11 + 4] = (char)((uint)iVar15 >> 0x18);
      iVar11 = iVar13;
    } while (iVar13 != 0x22);
    memcpy(&DAT_0001a84a,&local_76e,0x82);
    uVar26 = (local_6d4 << 0x18 | local_6d8 >> 8) - local_860;
    iVar11 = (local_6e4 >> 0x18 | local_6e0 << 8) - local_860;
    local_6e0 = CONCAT13((char)uVar26,(undefined3)local_6e0);
    iVar5 = (local_6d0 >> 0x18 | local_6cc << 8) - local_860;
    local_6dc = local_6dc & 0xff000000 | uVar26 >> 8;
    local_6d4 = local_6d4 & 0xff | iVar5 * 0x100;
    local_6e8 = local_6e8 & 0xff | iVar11 * 0x100;
    local_6e4 = CONCAT31(local_6e4._1_3_,(char)((uint)iVar11 >> 0x18));
    local_6cc = local_6cc & 0xffffff;
    local_6d0 = CONCAT31(local_6d0._1_3_,(char)((uint)iVar5 >> 0x18));
    local_6c8 = local_6c8 & 0xff000000;
    iVar5 = 0x22;
    do {
      iVar15 = iVar5 + 1;
      iVar5 = iVar5 * 10;
      iVar11 = *(int *)(local_840 + iVar5 + 1) +
               (*(int *)(local_840 + iVar5 + 1) - (int)local_85c) / 3;
      local_840[iVar5 + 1] = (char)iVar11;
      *(short *)(local_840 + iVar5 + 2) = (short)((uint)iVar11 >> 8);
      local_840[iVar5 + 4] = (char)((uint)iVar11 >> 0x18);
      iVar5 = iVar15;
    } while (iVar15 != 0x26);
    DAT_0001a8cc = local_6ec;
    DAT_0001a8d0 = local_6e8;
    DAT_0001a8d4 = local_6e4;
    DAT_0001a8d8 = local_6e0;
    DAT_0001a8dc = local_6dc;
    DAT_0001a8e0 = local_6d8;
    DAT_0001a8e4 = local_6d4;
    DAT_0001a8e8 = local_6d0;
    DAT_0001a8ec = local_6cc;
    DAT_0001a8f0 = local_6c8;
    if (((*(char **)(local_874 + 8) != (char *)0x0) && ('\x03' < **(char **)(local_874 + 8))) &&
       (iVar5 = dlt_user_log_write_start(local_874,pcVar6,4), 0 < iVar5)) {
      dlt_user_log_write_string(pcVar6,"init_data_object_media");
      dlt_user_log_write_finish(pcVar6);
    }
    FUN_0000dd64(*local_880,1);
    _local_840 = 1;
    local_83c = &no_source;
    local_838 = 1;
    FUN_0000ee00(pcVar6);
    piVar10 = local_880;
    FUN_0000e848(3,*local_880);
    FUN_0000e848(2,*piVar10);
    FUN_0000e848(5,*piVar10);
    FUN_0000ed18();
    FUN_0000ec24();
    if (((*(char **)(local_874 + 8) != (char *)0x0) && ('\x03' < **(char **)(local_874 + 8))) &&
       (iVar5 = dlt_user_log_write_start(local_874,pcVar6,4), 0 < iVar5)) {
      dlt_user_log_write_string(pcVar6,"init_data_object_phone");
      dlt_user_log_write_finish(pcVar6);
    }
    FUN_0000dd64(*local_88c,2);
    FUN_0000eb00();
    if (((*(char **)(local_874 + 8) != (char *)0x0) && ('\x03' < **(char **)(local_874 + 8))) &&
       (iVar5 = dlt_user_log_write_start(local_874,pcVar6,4), 0 < iVar5)) {
      dlt_user_log_write_string(pcVar6,"init_data_object_nav");
      dlt_user_log_write_finish(pcVar6);
    }
    FUN_0000dd64(*(undefined4 *)local_894,3);
    puVar22 = (undefined4 *)0x1a724;
    FUN_0000ea48();
    pbVar20 = &UNK_000110f3;
    do {
      pbVar20 = pbVar20 + 1;
      bVar1 = *pbVar20;
      pvVar8 = malloc((uint)bVar1 * 0xfc);
      puVar22 = puVar22 + 1;
      *puVar22 = pvVar8;
      if (pvVar8 == (void *)0x0) {
        if (((*(char **)(local_874 + 8) != (char *)0x0) && ('\x01' < **(char **)(local_874 + 8))) &&
           (iVar5 = dlt_user_log_write_start(local_874,pcVar6,2), 0 < iVar5)) {
          dlt_user_log_write_string(pcVar6,"Failed to allocate saved object array; size:");
          dlt_user_log_write_uint32(pcVar6,(uint)bVar1 * 0xfc);
          dlt_user_log_write_finish(pcVar6);
        }
        goto LAB_0000af70;
      }
    } while (pbVar20 != MAX_OBJECTS_PER_SOURCE + 0x10);
    iVar11 = 1;
    iVar5 = 0;
    do {
      switch(iVar5) {
      case 0:
        FUN_0000c308(0,5,&DAT_000110eb,1);
        FUN_0000c308(0,0x34,&default_name,2);
        FUN_0000c308(0,0x19,&DAT_000110eb,1);
        FUN_0000c308(0,0x20,&DAT_000110eb,1);
        FUN_0000c308(0,0x21,&normal,1);
        FUN_0000c308(0,0x22,&DAT_000110e9,1);
        FUN_0000c308(0,0x24,&DAT_000110e9,1);
        FUN_0000c308(0,0x35,&default_name,2);
        break;
      case 1:
        goto LAB_0000a770;
      case 2:
LAB_0000a770:
        FUN_0000c308(iVar5,5,&DAT_000110eb,1);
        FUN_0000c308(iVar5,6,&without_error,1);
        FUN_0000c308(iVar5,8,&invalid,2);
        FUN_0000c308(iVar5,7,&invalid,2);
      default:
switchD_0000a454_default:
        if (iVar11 == 0x11) goto code_r0x0000a7d8;
        break;
      case 3:
        FUN_0000c308(3,5,&DAT_000110eb,1);
        FUN_0000c308(3,6,&without_error,1);
        FUN_0000c308(3,8,&invalid,2);
        FUN_0000c308(3,7,&invalid,2);
        break;
      case 4:
        FUN_0000c308(4,5,&DAT_000110eb,1);
        FUN_0000c308(4,6,&without_error,1);
        FUN_0000c308(4,8,&invalid,2);
        FUN_0000c308(4,7,&invalid,2);
        break;
      case 5:
        FUN_0000c308(5,5,&DAT_000110eb,1);
        FUN_0000c308(5,6,&without_error,1);
        FUN_0000c308(5,8,&invalid,2);
        FUN_0000c308(5,7,&invalid,2);
        break;
      case 6:
        FUN_0000c308(6,5,&DAT_000110eb,1);
        FUN_0000c308(6,6,&without_error,1);
        FUN_0000c308(6,8,&invalid,2);
        FUN_0000c308(6,7,&invalid,2);
        break;
      case 7:
        goto switchD_0000a454_default;
      case 8:
        goto switchD_0000a454_default;
      case 9:
        FUN_0000c308(9,0x12,&default_name,2);
        break;
      case 10:
        goto switchD_0000a454_default;
      case 0xb:
        goto switchD_0000a454_default;
      case 0xc:
        FUN_0000c308(0xc,0x12,&default_name,2);
      }
      iVar5 = iVar5 + 1;
      iVar11 = iVar11 + 1;
    } while( true );
  }
  if ((*(char **)(local_874 + 8) != (char *)0x0) && ('\x01' < **(char **)(local_874 + 8))) {
    iVar5 = dlt_user_log_write_start(local_874,local_840,2);
    if (0 < iVar5) {
      dlt_user_log_write_string(local_840,"Null pointer received from driver");
      dlt_user_log_write_finish(local_840);
    }
  }
LAB_0000af70:
                    /* WARNING: Subroutine does not return */
  exit(1);
code_r0x0000a7d8:
  local_888 = &local_848;
  local_898 = (sem_t *)sem_send;
  sem_init((sem_t *)sem_send,0,0);
  local_86c = (sem_t *)sem_sync;
  sem_init((sem_t *)sem_sync,0,1);
  FUN_0000d1b4(200,200,200);
  FUN_0000e51c(0);
  usleep(200000);
  DAT_0001a770 = DAT_0001a770 + '\x01';
  FUN_0000e1e4(0);
  DAT_0001a770 = DAT_0001a770 + '\x01';
  usleep(200000);
  FUN_0000deac(0);
  DAT_0001a770 = DAT_0001a770 + '\x01';
  pthread_create(&pStack_850,(pthread_attr_t *)0x0,FUN_0001088c,(void *)0x0);
  sd_notify(0,"READY=1");
  local_868 = local_cd0;
  local_852 = 0;
  local_8a8 = (undefined1 *)&local_8d0;
  pcVar23 = local_cd0;
  if (((*(char **)(local_874 + 8) != (char *)0x0) &&
      (local_8a8 = (undefined1 *)&local_8d0, pcVar23 = local_cd0,
      '\x03' < **(char **)(local_874 + 8))) &&
     (local_8a8 = (undefined1 *)&local_8d0, iVar5 = dlt_user_log_write_start(local_874,pcVar6,4),
     pcVar23 = local_868, 0 < iVar5)) {
    dlt_user_log_write_string(pcVar6,"Reading thread started");
    dlt_user_log_write_finish(pcVar6);
    pcVar23 = local_868;
  }
  local_868 = pcVar23;
  iVar5 = mkfifo("/tmp/lvds_prototcol_fifo",0x1b6);
  if (((*(char **)(local_874 + 8) != (char *)0x0) && ('\x03' < **(char **)(local_874 + 8))) &&
     (iVar11 = dlt_user_log_write_start(local_874,pcVar6,4), 0 < iVar11)) {
    dlt_user_log_write_string(pcVar6,"Mkfifo lvds protocol fifo: retval: ");
    dlt_user_log_write_int32(pcVar6,iVar5);
    dlt_user_log_write_string(pcVar6," errno: ");
    piVar10 = __errno_location();
    dlt_user_log_write_int32(pcVar6,*piVar10);
    dlt_user_log_write_finish(pcVar6);
  }
  ppuVar9 = (undefined **)open("/tmp/lvds_prototcol_fifo",0);
  if (ppuVar9 != (undefined **)0x0) {
    local_8ac = &DAT_0001a660;
    local_860 = 0;
    local_8b0 = "Mute event received: ";
    local_8b4 = "Ack received for: ";
    pcVar23 = local_874;
    do {
      iVar5 = 4;
      iVar11 = 0;
      while (iVar15 = FUN_0000c72c(ppuVar9,pcVar6 + iVar11,iVar5), iVar5 == iVar15) {
        iVar15 = memcmp(pcVar6,ppuVar24[0x3d],4);
        if (iVar15 == 0) {
          uVar26 = FUN_0000c72c(ppuVar9,local_868,2);
          if (uVar26 != 2) goto LAB_0000aa84;
          memcpy(&local_852,local_868,2);
          local_860 = (uint)local_852;
          uVar26 = local_860;
          if (0x3ff < local_860) {
            uVar26 = 0x400;
          }
          uVar26 = FUN_0000c72c(ppuVar9,local_868,uVar26);
          if (((*(char **)(pcVar23 + 8) != (char *)0x0) && ('\x04' < **(char **)(pcVar23 + 8))) &&
             (iVar5 = dlt_user_log_write_start(pcVar23,pcVar6,5), 0 < iVar5)) {
            dlt_user_log_write_string(pcVar6,"Data frame size: ");
            dlt_user_log_write_uint16(pcVar6,local_860);
            dlt_user_log_write_string(pcVar6," : ");
            dlt_user_log_write_raw(pcVar6,local_868,local_860);
            dlt_user_log_write_finish(pcVar6);
          }
          goto LAB_0000aad8;
        }
        uVar3 = stack0xfffff7c1;
        _local_840 = CONCAT13(uStack_83e._1_1_,uVar3);
        if (iVar5 == 4) {
          iVar5 = 1;
          iVar11 = 3;
        }
      }
      uVar26 = 0xfffffff5;
LAB_0000aa84:
      if (((*(char **)(pcVar23 + 8) != (char *)0x0) && ('\x01' < **(char **)(pcVar23 + 8))) &&
         (iVar5 = dlt_user_log_write_start(pcVar23,pcVar6,2), 0 < iVar5)) {
        dlt_user_log_write_string(pcVar6,"Invalid read of frame size: ");
        dlt_user_log_write_int32(pcVar6,uVar26);
        dlt_user_log_write_finish(pcVar6);
      }
LAB_0000aad8:
      __sem = local_86c;
      if (local_860 == uVar26) {
        cVar4 = *local_868;
        if (cVar4 == '\x01') {
          local_878 = (undefined4 *)(local_860 - 1);
          pcVar18 = local_868 + 1;
          if ((local_868 != (char *)0xffffffff && local_860 != 1) &&
             (local_87c = (char *)(uint)(byte)local_868[1], local_87c != (char *)0x0)) {
            local_85c = (char *)0x0;
            local_89c = "KPI_Perf_Export_03: Source change received from controller";
            local_8a0 = (undefined **)&DAT_0001a660;
            local_8a4 = "Lc state received: ";
            puVar22 = (undefined4 *)0x1;
            local_890 = ppuVar9;
            local_884 = ppuVar24;
            local_864 = pcVar6;
            do {
              cVar4 = pcVar18[(int)puVar22];
              iVar5 = (int)puVar22 + 2;
              local_870 = pcVar18 + iVar5;
              uVar26 = (uint)(byte)(pcVar18 + (int)puVar22)[1];
              sem_wait(local_86c);
              if (cVar4 == '\a') {
                DAT_0001a8f5 = pcVar18[iVar5] != '\0';
              }
              else {
                if (uVar26 == 4 && cVar4 == '\x04') {
                  if (((*(char **)(pcVar23 + 8) != (char *)0x0) &&
                      ('\x03' < **(char **)(pcVar23 + 8))) &&
                     (iVar11 = dlt_user_log_write_start(pcVar23,local_864,4), 0 < iVar11)) {
                    dlt_user_log_write_string(local_864,local_8a4);
                    dlt_user_log_write_uint8(local_864,pcVar18[iVar5]);
                    dlt_user_log_write_finish(local_864);
                  }
                  if (pcVar18[iVar5] == '0') {
                    if (DAT_0001a8f4 == '\0') {
                      FUN_0000c110(4);
                      *local_8a0 = (undefined *)0x11;
                      DAT_0001a8f4 = '\x01';
                    }
                  }
                  else if ((pcVar18[iVar5] == ' ') && (DAT_0001a8f4 == '\x01')) {
                    DAT_0001a8f4 = '\0';
                    FUN_0000f59c((uint)(byte)local_884[0x3b][0x17] |
                                 *(int *)(local_884[0x3b] + 0x18) << 8);
                    *local_8ac = 0x11;
                  }
                }
                if (cVar4 == '\x02' && uVar26 == 1) {
                  if (((*(char **)(pcVar23 + 8) != (char *)0x0) &&
                      ('\x03' < **(char **)(pcVar23 + 8))) &&
                     (iVar11 = dlt_user_log_write_start(pcVar23,local_864,4), 0 < iVar11)) {
                    dlt_user_log_write_string(local_864,local_89c);
                    dlt_user_log_write_finish(local_864);
                  }
                  FUN_0000f6d4(pcVar18[iVar5]);
                }
              }
              bVar25 = uVar26 == 1;
              if (cVar4 == '\x01' && bVar25) {
                if (((*(char **)(pcVar23 + 8) != (char *)0x0) && ('\x03' < **(char **)(pcVar23 + 8))
                    ) && (iVar11 = dlt_user_log_write_start(pcVar23,local_864,4), 0 < iVar11)) {
                  dlt_user_log_write_string(local_864,local_8b0);
                  dlt_user_log_write_uint8(local_864,pcVar18[iVar5]);
                  dlt_user_log_write_finish(local_864);
                }
                local_848 = local_870;
                local_844 = 1;
                local_84c = 2;
                local_8d0 = (char *)0x1;
                FUN_0000ee00(&local_84c);
                FUN_0000c110(local_8d0);
                *(char *)((int)local_880 + 5) = (char)local_8d0;
              }
              if (cVar4 == '\x03' && bVar25) {
                FUN_0000d764(0,0,pcVar18[iVar5]);
                if (((*(char **)(pcVar23 + 8) != (char *)0x0) && ('\x03' < **(char **)(pcVar23 + 8))
                    ) && (iVar11 = dlt_user_log_write_start(pcVar23,local_864,4), 0 < iVar11)) {
                  dlt_user_log_write_string(local_864,local_8b4);
                  dlt_user_log_write_uint8(local_864,pcVar18[iVar5]);
                  dlt_user_log_write_finish(local_864);
                }
              }
              if (cVar4 == '\x06' && bVar25) {
                if (((*(char **)(pcVar23 + 8) != (char *)0x0) && ('\x01' < **(char **)(pcVar23 + 8))
                    ) && (iVar11 = dlt_user_log_write_start(pcVar23,local_864,2), 0 < iVar11)) {
                  dlt_user_log_write_string(local_864,"Retransmit request received: ");
                  dlt_user_log_write_int8(local_864,(int)pcVar18[iVar5]);
                  dlt_user_log_write_finish(local_864);
                }
                FUN_0000d764(1,0,pcVar18[iVar5]);
              }
              sem_post(local_86c);
              iVar5 = FUN_0000fa68();
              if (iVar5 == 0) {
                if (((*(char **)(pcVar23 + 8) != (char *)0x0) && ('\x03' < **(char **)(pcVar23 + 8))
                    ) && (iVar5 = dlt_user_log_write_start(pcVar23,local_864,4), 0 < iVar5)) {
                  dlt_user_log_write_string(local_864,"Sem post done event");
                  dlt_user_log_write_finish(local_864);
                }
                sem_post(local_898);
              }
              puVar22 = (undefined4 *)((int)puVar22 + uVar26 + 2);
            } while ((puVar22 < local_878) && (local_85c = local_85c + 1, local_85c < local_87c));
            ppuVar9 = local_890;
            ppuVar24 = local_884;
            pcVar6 = local_864;
          }
        }
        else if (cVar4 == '\0') {
          local_87c = (char *)(local_860 - 5);
          local_85c = local_868 + 5;
          if (local_868 != (char *)0xfffffffb && local_860 != 5) {
            pcVar18 = (char *)(uint)(byte)local_868[5];
            local_89c = pcVar18;
            if ((byte)local_868[6] != 0) {
              local_884 = (undefined **)((byte)local_868[6] + 1);
              local_8a4 = "Validation failed for object: ";
              local_890 = (undefined **)(1 << (int)pcVar18);
              local_8b8 = " export source: ";
              ppuVar21 = (undefined **)0x1;
              local_878 = (undefined4 *)ppuVar24[0x3a];
              local_8c0 = &DAT_0001a710;
              local_8bc = "Invalid export source";
              pcVar27 = (char *)0x2;
              local_8c4 = "Data export received: export source: ";
              local_8c8 = " current source: ";
              local_8a0 = ppuVar9;
              local_870 = pcVar6;
              local_864 = pcVar23;
              do {
                pcVar16 = local_85c + (int)pcVar27;
                iVar5 = memcmp(pcVar16,local_878,2);
                pcVar23 = local_864;
                pcVar6 = local_870;
                ppuVar9 = local_8a0;
                if (iVar5 != 0) {
                  if (((*(char **)(local_864 + 8) != (char *)0x0) &&
                      ('\x01' < **(char **)(local_864 + 8))) &&
                     (iVar5 = dlt_user_log_write_start(local_864,local_870,2), 0 < iVar5)) {
                    dlt_user_log_write_string(pcVar6,"Invalid start of object");
                    dlt_user_log_write_finish(pcVar6);
                  }
                  goto LAB_0000ab38;
                }
                bVar1 = pcVar16[2];
                uVar26 = (uint)bVar1;
                uVar19 = (uint)*(ushort *)(pcVar16 + 3);
                sem_wait(__sem);
                pcVar27 = pcVar27 + 5;
                if (((char *)0x10 < pcVar18) ||
                   ((*(uint *)(ppuVar24[0x36] + uVar26 * 4) & (uint)local_890) == 0)) {
                  if ((*(char **)(local_864 + 8) != (char *)0x0) &&
                     (('\x03' < **(char **)(local_864 + 8) &&
                      (iVar5 = dlt_user_log_write_start(local_864,local_870,4), 0 < iVar5)))) {
                    dlt_user_log_write_string(local_870,local_8a4);
                    dlt_user_log_write_int8(local_870,(int)(char)bVar1);
                    dlt_user_log_write_string(local_870,local_8b8);
                    dlt_user_log_write_int32(local_870,pcVar18);
                    dlt_user_log_write_finish(local_870);
                  }
                  goto LAB_0000b128;
                }
                if (((*(char **)(local_864 + 8) != (char *)0x0) &&
                    ('\x05' < **(char **)(local_864 + 8))) &&
                   (iVar5 = dlt_user_log_write_start(local_864,local_870,6), 0 < iVar5)) {
                  dlt_user_log_write_string(local_870,local_8c4);
                  dlt_user_log_write_int32(local_870,pcVar18);
                  dlt_user_log_write_string(local_870,local_8c8);
                  dlt_user_log_write_int32
                            (local_870,
                             (uint)(byte)ppuVar24[0x3b][0x17] | *(int *)(ppuVar24[0x3b] + 0x18) << 8
                            );
                  dlt_user_log_write_finish(local_870);
                }
                pcVar6 = local_85c + (int)pcVar27;
                if (uVar26 == 0x20 && pcVar18 == (char *)0x0) {
                  local_8d0 = local_85c + (int)pcVar27;
                  cVar4 = FUN_00010c2c(local_85c[(int)pcVar27]);
                  local_85c[(int)pcVar27] = cVar4;
                  pcVar6 = local_8d0;
                }
                local_84c = uVar26;
                local_848 = pcVar6;
                local_844 = uVar19;
                switch(pcVar18) {
                case (char *)0x0:
                  break;
                case (char *)0x1:
                  break;
                case (char *)0x2:
                  break;
                case (char *)0x3:
                  break;
                case (char *)0x4:
                  break;
                case (char *)0x5:
                  break;
                case (char *)0x6:
                  break;
                case (char *)0x7:
                  break;
                case (char *)0x8:
                  break;
                case (char *)0x9:
                  break;
                case (char *)0xa:
                  break;
                case (char *)0xb:
                  break;
                case (char *)0xc:
                default:
                  if (((*(char **)(local_864 + 8) != (char *)0x0) &&
                      ('\x01' < **(char **)(local_864 + 8))) &&
                     (iVar5 = dlt_user_log_write_start(local_864,local_870,2), 0 < iVar5)) {
                    dlt_user_log_write_string(local_870,local_8bc);
                    dlt_user_log_write_finish(local_870);
                  }
                  goto LAB_0000b128;
                case (char *)0xd:
                  if ((DAT_0001a8f4 == '\0') &&
                     (FUN_0000f354(&local_84c),
                     ((uint)(byte)ppuVar24[0x3b][0x17] | *(int *)(ppuVar24[0x3b] + 0x18) << 8) ==
                     0xd)) {
                    FUN_0000c110(1);
                    *(undefined1 *)((int)local_880 + 5) = 0;
                    *(undefined1 *)((int)local_88c + 5) = 1;
                  }
                  goto LAB_0000b128;
                case (char *)0xe:
                  if (DAT_0001a8f4 == '\0') {
                    FUN_0000f354(&local_84c);
                    FUN_0000c110(1);
                    *(undefined1 *)((int)local_894 + 5) = 1;
                  }
                  goto LAB_0000b128;
                case (char *)0xf:
                }
                if ((pcVar18 ==
                     (char *)((uint)(byte)ppuVar24[0x3b][0x17] |
                             *(int *)(ppuVar24[0x3b] + 0x18) << 8)) &&
                   ((char *)(uint)*(byte *)(local_8c0 + 0x79) == (char *)0x0)) {
                  local_8d0 = pcVar6;
                  local_8cc = (char *)(uint)*(byte *)(local_8c0 + 0x79);
                  FUN_0000f354(&local_84c);
                  FUN_0000c110(1);
                  *(char *)((int)local_88c + 5) = (char)local_8cc;
                  *(undefined1 *)((int)local_880 + 5) = 1;
                  pcVar6 = local_8d0;
                }
                FUN_0000c308(pcVar18,uVar26,pcVar6,uVar19);
LAB_0000b128:
                pcVar27 = pcVar27 + uVar19;
                sem_post(__sem);
              } while ((pcVar27 < local_87c) &&
                      (ppuVar21 = (undefined **)((int)ppuVar21 + 1), ppuVar21 != local_884));
              pcVar23 = local_864;
              ppuVar9 = local_8a0;
              pcVar6 = local_870;
            }
            if (((*(char **)(pcVar23 + 8) != (char *)0x0) && ('\x03' < **(char **)(pcVar23 + 8))) &&
               (iVar5 = dlt_user_log_write_start(pcVar23,pcVar6,4), 0 < iVar5)) {
              dlt_user_log_write_string
                        (pcVar6,"KPI_Perf_Export_03: Export data received from controller");
              dlt_user_log_write_finish(pcVar6);
            }
            if (((local_89c ==
                  (char *)((uint)(byte)ppuVar24[0x3b][0x17] | *(int *)(ppuVar24[0x3b] + 0x18) << 8))
                || (local_89c == (char *)0xe)) && (iVar5 = FUN_0000fa68(), iVar5 == 0)) {
              if (((*(char **)(pcVar23 + 8) != (char *)0x0) && ('\x03' < **(char **)(pcVar23 + 8)))
                 && (iVar5 = dlt_user_log_write_start(pcVar23,pcVar6,4), 0 < iVar5)) {
                dlt_user_log_write_string(pcVar6,"Sem post done export data");
                dlt_user_log_write_finish(pcVar6);
              }
              sem_post(local_898);
            }
          }
        }
        else if (cVar4 == '\x02') {
          local_85c = (char *)(local_860 - 1);
          pcVar18 = local_868 + 1;
          if (local_868 != (char *)0xffffffff && local_860 != 1) {
            pcVar16 = (char *)0x0;
            pcVar27 = (char *)(uint)(byte)local_868[1];
            if (pcVar27 != (char *)0x0) {
              local_870 = (char *)&DAT_0001a660;
              local_878 = &DAT_0001a660;
              local_89c = "ET frame: ";
              pcVar17 = (char *)0x1;
              local_8a0 = (undefined **)0x114a8;
              local_87c = (char *)&DAT_0001a660;
              local_8a4 = "Ack timeout: ";
              local_890 = ppuVar24;
              local_884 = ppuVar9;
              local_864 = pcVar6;
              do {
                pcVar6 = pcVar17 + 2;
                cVar4 = pcVar18[(int)pcVar17];
                uVar26 = (uint)(byte)(pcVar18 + (int)pcVar17)[1];
                if (cVar4 == '\x01' && uVar26 == 1) {
                  pcVar12 = *(char **)(pcVar23 + 8);
                  *(ushort *)(local_870 + 0x4a) = (ushort)(byte)pcVar18[(int)pcVar6] * 0x32;
                  if (((pcVar12 != (char *)0x0) && ('\x04' < *pcVar12)) &&
                     (local_8d0 = pcVar27, local_8cc = pcVar6,
                     iVar5 = dlt_user_log_write_start(pcVar23,local_864,5), pcVar6 = local_8cc,
                     pcVar27 = local_8d0, 0 < iVar5)) {
                    dlt_user_log_write_string(local_864,local_89c);
                    dlt_user_log_write_uint16(local_864,*(undefined2 *)(local_870 + 0x4a));
                    dlt_user_log_write_finish(local_864);
                    pcVar6 = local_8cc;
                    pcVar27 = local_8d0;
                  }
                }
                if (cVar4 == '\x02' && uVar26 == 1) {
                  pcVar12 = *(char **)(pcVar23 + 8);
                  *(ushort *)(local_878 + 0x13) = (ushort)(byte)pcVar18[(int)pcVar6] * 0x32;
                  if (((pcVar12 != (char *)0x0) && ('\x04' < *pcVar12)) &&
                     (local_8d0 = pcVar27, local_8cc = pcVar6,
                     iVar5 = dlt_user_log_write_start(pcVar23,local_864,5), pcVar6 = local_8cc,
                     pcVar27 = local_8d0, 0 < iVar5)) {
                    dlt_user_log_write_string(local_864,local_8a0);
                    dlt_user_log_write_uint16(local_864,*(undefined2 *)(local_878 + 0x13));
                    dlt_user_log_write_finish(local_864);
                    pcVar6 = local_8cc;
                    pcVar27 = local_8d0;
                  }
                }
                pcVar12 = local_87c;
                if (cVar4 == '\x03' && uVar26 == 1) {
                  pcVar14 = *(char **)(pcVar23 + 8);
                  *(ushort *)(local_87c + 0x48) = (ushort)(byte)pcVar18[(int)pcVar6] * 0x32;
                  if (((pcVar14 != (char *)0x0) && ('\x04' < *pcVar14)) &&
                     (local_8d0 = pcVar27, iVar5 = dlt_user_log_write_start(pcVar23,local_864,5),
                     pcVar27 = local_8d0, 0 < iVar5)) {
                    dlt_user_log_write_string(local_864,local_8a4);
                    dlt_user_log_write_uint16(local_864,*(undefined2 *)(pcVar12 + 0x48));
                    dlt_user_log_write_finish(local_864);
                    pcVar27 = local_8d0;
                  }
                }
                pcVar17 = pcVar17 + uVar26 + 2;
              } while ((pcVar17 < local_85c) && (pcVar16 = pcVar16 + 1, pcVar16 < pcVar27));
              ppuVar9 = local_884;
              ppuVar24 = local_890;
              pcVar6 = local_864;
            }
            if ((((DAT_0001a6a8 != 0) && (DAT_0001a6aa != 0)) && (DAT_0001a6ac != 0)) &&
               (iVar5 = FUN_0000d1b4(), iVar5 != 0)) goto LAB_0000af70;
          }
        }
      }
      else if (((*(char **)(pcVar23 + 8) != (char *)0x0) && ('\x01' < **(char **)(pcVar23 + 8))) &&
              (iVar5 = dlt_user_log_write_start(pcVar23,pcVar6,2), 0 < iVar5)) {
        dlt_user_log_write_string(pcVar6,"Invalid data size: ");
        dlt_user_log_write_int32(pcVar6,uVar26);
        dlt_user_log_write_finish(pcVar6);
      }
LAB_0000ab38:
    } while (DAT_0001a8f5 != '\x01');
    if (((*(char **)(local_874 + 8) != (char *)0x0) && ('\x03' < **(char **)(local_874 + 8))) &&
       (iVar5 = dlt_user_log_write_start(local_874,pcVar6,4), 0 < iVar5)) {
      dlt_user_log_write_string(pcVar6,"Received quit event");
      dlt_user_log_write_finish(pcVar6);
    }
  }
  if (((*(char **)(local_874 + 8) != (char *)0x0) && ('\x03' < **(char **)(local_874 + 8))) &&
     (iVar5 = dlt_user_log_write_start(local_874,pcVar6,4), 0 < iVar5)) {
    dlt_user_log_write_string(pcVar6,"Exiting...");
    dlt_user_log_write_finish(pcVar6);
  }
  dlt_unregister_context(local_874);
  dlt_unregister_app();
  return 0;
}



//==== entry @ 0000be2c size=48

void processEntry entry(undefined4 param_1,undefined4 param_2,undefined1 param_3)

{
  __libc_start_main(FUN_000095c4,param_2,&param_3,FUN_00010ccc,&DAT_00010d30,param_1);
                    /* WARNING: Subroutine does not return */
  abort();
}



//==== FUN_0000be68 @ 0000be68 size=40

/* WARNING: Removing unreachable block (ram,0x0000be7c) */

void FUN_0000be68(void)

{
  __gmon_start__();
  return;
}



//==== FUN_0000be8c @ 0000be8c size=52

/* WARNING: Removing unreachable block (ram,0x0000beb8) */
/* WARNING: Removing unreachable block (ram,0x0000bea8) */

void FUN_0000be8c(void)

{
  return;
}



//==== _FINI_0 @ 0000bf04 size=40

void _FINI_0(void)

{
  if (_edata == '\0') {
    FUN_0000be8c();
    _edata = 1;
    return;
  }
  return;
}



//==== _INIT_0 @ 0000bf2c size=116

/* WARNING: Removing unreachable block (ram,0x0000beec) */
/* WARNING: Removing unreachable block (ram,0x0000bef8) */
/* WARNING: Removing unreachable block (ram,0x0000bf54) */
/* WARNING: Removing unreachable block (ram,0x0000befc) */

void _INIT_0(void)

{
  return;
}



//==== FUN_0000bf60 @ 0000bf60 size=132

uint FUN_0000bf60(int param_1,int param_2)

{
  byte *pbVar1;
  uint uVar2;
  int iVar3;
  uint uVar4;
  ushort local_a;
  
  param_2 = param_2 + -2;
  if (param_2 == 0) {
    local_a = 0;
    uVar4 = 0;
  }
  else {
    uVar2 = 0xffff;
    iVar3 = 0;
    do {
      pbVar1 = (byte *)(param_1 + iVar3);
      iVar3 = iVar3 + 1;
      uVar2 = ((uint)*(ushort *)(&DAT_00010d40 + ((uint)*pbVar1 ^ uVar2 >> 8) * 2) ^ uVar2 << 8) &
              0xffff;
    } while (iVar3 != param_2);
    uVar4 = ~uVar2 & 0xffff;
    local_a = (ushort)((~uVar2 & 0xff) << 8) | (ushort)(uVar4 >> 8);
  }
  memcpy((void *)(param_1 + param_2),&local_a,2);
  return uVar4;
}



//==== FUN_0000bfe8 @ 0000bfe8 size=296

undefined4 FUN_0000bfe8(undefined4 param_1)

{
  switch(param_1) {
  case 3:
    return 0;
  case 4:
    return 0;
  case 5:
    break;
  case 6:
    break;
  case 7:
    break;
  case 8:
    break;
  case 9:
    break;
  case 10:
    break;
  case 0xb:
    break;
  case 0xc:
    break;
  case 0xd:
    break;
  case 0xe:
    break;
  case 0xf:
    break;
  case 0x10:
    break;
  case 0x11:
    break;
  case 0x12:
    break;
  case 0x13:
    break;
  case 0x14:
    break;
  case 0x15:
    return 0;
  case 0x16:
    break;
  case 0x17:
    break;
  case 0x18:
    break;
  case 0x19:
    break;
  case 0x1a:
    break;
  case 0x1b:
    break;
  case 0x1c:
    break;
  case 0x1d:
    break;
  case 0x1e:
    break;
  case 0x1f:
    break;
  case 0x20:
    break;
  case 0x21:
    break;
  case 0x22:
    break;
  case 0x23:
    return 0;
  case 0x24:
    break;
  case 0x25:
    return 0;
  case 0x26:
    break;
  case 0x27:
    break;
  case 0x28:
    break;
  case 0x29:
    break;
  case 0x2a:
    break;
  case 0x2b:
    break;
  case 0x2c:
    break;
  case 0x2d:
    break;
  case 0x2e:
    break;
  case 0x2f:
    break;
  case 0x30:
    break;
  case 0x31:
    break;
  case 0x32:
    break;
  case 0x33:
    break;
  case 0x34:
    break;
  case 0x35:
    break;
  case 0x36:
    break;
  case 0x37:
    break;
  case 0x38:
    break;
  case 0x39:
    return 0;
  case 0x3a:
    break;
  case 0x3b:
    break;
  case 0x3c:
    break;
  case 0x3d:
    break;
  case 0x3e:
    break;
  case 0x3f:
    break;
  case 0x40:
    return 0;
  case 0x41:
    return 0;
  case 0x42:
    return 0;
  case 0x43:
    break;
  case 0x44:
    return 0;
  }
  return 0xffffffea;
}



//==== FUN_0000c110 @ 0000c110 size=452

void FUN_0000c110(int param_1)

{
  int iVar1;
  undefined1 auStack_830 [2076];
  
  if (((protocol_dlt_ctxt._8_4_ != 0) && ('\x03' < *(char *)protocol_dlt_ctxt._8_4_)) &&
     (iVar1 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_830,4), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_830,"Current sequence: ");
    dlt_user_log_write_int32(auStack_830,protocol_state._16_4_);
    dlt_user_log_write_string(auStack_830," next sequence: ");
    dlt_user_log_write_int32(auStack_830,DAT_0001a710);
    dlt_user_log_write_string(auStack_830," requested sequence: ");
    dlt_user_log_write_int32(auStack_830,param_1);
    dlt_user_log_write_finish(auStack_830);
  }
  iVar1 = DAT_0001a710;
  if (protocol_state._16_4_ != param_1) {
    if (param_1 == 1) {
      if ((DAT_0001a710 - 2U < 2) || (DAT_0001a660 != 0x11)) {
        if (protocol_dlt_ctxt._8_4_ == 0) {
          return;
        }
        if (*(char *)protocol_dlt_ctxt._8_4_ < '\x03') {
          return;
        }
        iVar1 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_830,3);
        if (iVar1 < 1) {
          return;
        }
        dlt_user_log_write_string(auStack_830,"Skip sequence due to priority !");
        dlt_user_log_write_finish(auStack_830);
        return;
      }
    }
    else {
      if (param_1 == 4) {
        protocol_state._16_4_ = 4;
        DAT_0001a710 = 0;
        return;
      }
      if (param_1 == 0) {
        DAT_0001a710 = 0;
        protocol_state._16_4_ = iVar1;
        return;
      }
    }
    if (protocol_state._16_4_ == 0) {
      protocol_state._16_4_ = param_1;
    }
    else {
      DAT_0001a710 = param_1;
    }
  }
  return;
}



//==== FUN_0000c308 @ 0000c308 size=756

undefined4 FUN_0000c308(int param_1,uint param_2,void *param_3,size_t param_4)

{
  byte *pbVar1;
  undefined4 uVar2;
  int iVar3;
  size_t __n;
  uint uVar4;
  int iVar5;
  uint uVar6;
  uint local_844;
  undefined1 auStack_840 [2076];
  
  if (param_3 == (void *)0x0) {
    uVar2 = 0xffffffea;
  }
  else {
    local_844 = param_2;
    if ((byte)MAX_OBJECTS_PER_SOURCE[param_1] == 0) {
      uVar6 = (uint)(byte)(&DAT_0001a714)[param_1];
      uVar4 = 0;
    }
    else {
      uVar6 = (uint)(byte)(&DAT_0001a714)[param_1];
      if (uVar6 == 0) goto LAB_0000c3bc;
      pbVar1 = (byte *)(&DAT_0001a728)[param_1];
      if (*pbVar1 == param_2) {
        iVar5 = 0;
        uVar4 = 0;
LAB_0000c440:
        if ((protocol_dlt_ctxt._8_4_ != 0) && ('\x04' < *(char *)protocol_dlt_ctxt._8_4_)) {
          iVar3 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_840,5);
          if (0 < iVar3) {
            dlt_user_log_write_string(auStack_840,"Save object append: ");
            dlt_user_log_write_int32(auStack_840,param_1);
            dlt_user_log_write_string(auStack_840," object_id: ");
            dlt_user_log_write_raw(auStack_840,&local_844,1);
            dlt_user_log_write_string(auStack_840," data:");
            dlt_user_log_write_raw(auStack_840,param_3,param_4 & 0xffff);
            dlt_user_log_write_finish(auStack_840);
          }
          pbVar1 = (byte *)(&DAT_0001a728)[param_1];
          uVar6 = (uint)(byte)(&DAT_0001a714)[param_1];
        }
        __n = param_4;
        if (0xf9 < param_4) {
          __n = 0xfa;
        }
        pbVar1[iVar5 + 1] = (byte)__n;
        memcpy(pbVar1 + iVar5 + 2,param_3,__n);
      }
      else {
        uVar4 = 0;
        iVar5 = 0xfc;
        while( true ) {
          uVar4 = uVar4 + 1;
          if (((byte)MAX_OBJECTS_PER_SOURCE[param_1] <= uVar4) || (uVar6 <= uVar4)) break;
          if (pbVar1[iVar5] == param_2) goto LAB_0000c440;
          iVar5 = iVar5 + 0xfc;
        }
      }
    }
    if (uVar4 == uVar6) {
LAB_0000c3bc:
      if ((protocol_dlt_ctxt._8_4_ != 0) && ('\x04' < *(char *)protocol_dlt_ctxt._8_4_)) {
        iVar5 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_840,5);
        if (0 < iVar5) {
          dlt_user_log_write_string(auStack_840,"Save object new: ");
          dlt_user_log_write_int32(auStack_840,param_1);
          dlt_user_log_write_string(auStack_840," object_id: ");
          dlt_user_log_write_raw(auStack_840,&local_844,1);
          dlt_user_log_write_string(auStack_840," data:");
          dlt_user_log_write_raw(auStack_840,param_3,param_4 & 0xffff);
          dlt_user_log_write_finish(auStack_840);
        }
      }
      if (0xf9 < param_4) {
        param_4 = 0xfa;
      }
      iVar5 = (&DAT_0001a728)[param_1] + uVar6 * 0xfc;
      *(char *)((&DAT_0001a728)[param_1] + uVar6 * 0xfc) = (char)local_844;
      *(char *)(iVar5 + 1) = (char)param_4;
      memcpy((void *)(iVar5 + 2),param_3,param_4);
      (&DAT_0001a714)[param_1] = (&DAT_0001a714)[param_1] + '\x01';
      return 0;
    }
    uVar2 = 0;
  }
  return uVar2;
}



//==== FUN_0000c630 @ 0000c630 size=232

void FUN_0000c630(int param_1)

{
  int iVar1;
  int iVar2;
  int iVar3;
  int local_82c;
  undefined1 auStack_828 [2072];
  
  iVar2 = 0;
  while( true ) {
    iVar3 = iVar2 + 1;
    iVar1 = iVar2 * 6;
    if (*(int *)(&DAT_0001a664 + iVar2 * 3) == param_1) break;
    iVar2 = iVar3;
    if (iVar3 == 10) {
      return;
    }
  }
  *(short *)(&DAT_0001a668 + iVar1) = *(short *)(&DAT_0001a668 + iVar1) + 1;
  if (protocol_dlt_ctxt._8_4_ == 0) {
    return;
  }
  if (*(char *)protocol_dlt_ctxt._8_4_ < '\x04') {
    return;
  }
  local_82c = param_1;
  iVar2 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_828,4);
  if (iVar2 < 1) {
    return;
  }
  dlt_user_log_write_string(auStack_828,"picture counter incremented: ");
  dlt_user_log_write_raw(auStack_828,&local_82c,1);
  dlt_user_log_write_string(auStack_828,"counter: ");
  dlt_user_log_write_uint16(auStack_828,*(undefined2 *)(&DAT_0001a668 + iVar1));
  dlt_user_log_write_finish(auStack_828);
  return;
}



//==== FUN_0000c72c @ 0000c72c size=228

int FUN_0000c72c(int param_1,int param_2,int param_3)

{
  ssize_t sVar1;
  int *piVar2;
  int iVar3;
  undefined1 auStack_838 [2076];
  
  if (param_2 == 0) {
    param_3 = -0x16;
  }
  else if (0 < param_3) {
    iVar3 = 0;
    do {
      sVar1 = read(param_1,(void *)(param_2 + iVar3),param_3 - iVar3);
      if (sVar1 < 1) {
        if (sVar1 == 0) {
          return iVar3;
        }
        if (((protocol_dlt_ctxt._8_4_ != 0) && ('\x01' < *(char *)protocol_dlt_ctxt._8_4_)) &&
           (iVar3 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_838,2), 0 < iVar3)) {
          dlt_user_log_write_string(auStack_838,"Read from file failed; errno:");
          piVar2 = __errno_location();
          dlt_user_log_write_int32(auStack_838,*piVar2);
          dlt_user_log_write_finish(auStack_838);
        }
        return sVar1;
      }
      iVar3 = iVar3 + sVar1;
    } while (iVar3 < param_3);
  }
  return param_3;
}



//==== FUN_0000c81c @ 0000c81c size=1892

undefined4 FUN_0000c81c(int param_1,int param_2)

{
  undefined1 uVar1;
  undefined1 uVar2;
  undefined1 uVar3;
  char *__s1;
  int iVar4;
  undefined4 uVar5;
  int iVar6;
  size_t __n;
  uint uVar7;
  char local_ae4 [16];
  uint local_ad4;
  stat sStack_ad0;
  char local_a74 [252];
  char local_978 [320];
  undefined1 auStack_838 [2072];
  
  local_a74[0] = '\0';
  local_a74[1] = '\0';
  local_a74[2] = '\0';
  local_a74[3] = '\0';
  memset(local_a74 + 4,0,0xf6);
  local_ae4[8] = '\0';
  local_ae4[9] = '\0';
  local_ae4[10] = '\0';
  local_ae4[0xb] = '\0';
  local_ae4[0] = '\0';
  local_ae4[1] = '\0';
  local_ae4[2] = '\0';
  local_ae4[3] = '\0';
  local_ae4[0xc] = '\0';
  local_ae4[0xd] = '\0';
  local_ae4[0xe] = '\0';
  local_ae4[0xf] = '\0';
  local_ae4[4] = '\0';
  local_ae4[5] = '\0';
  local_ae4[6] = '\0';
  local_ae4[7] = '\0';
  local_978[0] = '\0';
  local_978[1] = '\0';
  local_978[2] = '\0';
  local_978[3] = '\0';
  local_ad4 = 0;
  memset(local_978 + 4,0,0x13c);
  if ((param_2 == 0 || param_1 == 0) || (uVar7 = *(uint *)(param_2 + 8), 0xf9 < uVar7)) {
    return 0xffffffea;
  }
  if ((protocol_dlt_ctxt._8_4_ != 0) && ('\x03' < *(char *)protocol_dlt_ctxt._8_4_)) {
    iVar4 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_838,4);
    if (0 < iVar4) {
      dlt_user_log_write_string(auStack_838,"Handle picture conversion: type:");
      dlt_user_log_write_raw(auStack_838,param_2,1);
      dlt_user_log_write_string(auStack_838,"size: ");
      dlt_user_log_write_int32(auStack_838,*(undefined4 *)(param_2 + 8));
      dlt_user_log_write_string(auStack_838," data: ");
      dlt_user_log_write_raw(auStack_838,*(undefined4 *)(param_2 + 4),*(undefined2 *)(param_2 + 8));
      dlt_user_log_write_finish(auStack_838);
    }
    uVar7 = *(uint *)(param_2 + 8);
  }
  __n = uVar7;
  if (0xf5 < uVar7) {
    __n = 0xf6;
  }
  if (0xf9 < uVar7) {
    uVar7 = 0xfa;
  }
  memcpy(local_a74,
         (void *)CONCAT13(*(undefined1 *)(param_2 + 7),
                          CONCAT12(*(undefined1 *)(param_2 + 6),
                                   CONCAT11(*(undefined1 *)(param_2 + 5),
                                            *(undefined1 *)(param_2 + 4)))),__n);
  local_a74[uVar7] = '\0';
  __s1 = strrchr(local_a74,0x2e);
  if (__s1 == (char *)0x0) {
    if (protocol_dlt_ctxt._8_4_ == 0) {
      return 0xffffffea;
    }
    if (*(char *)protocol_dlt_ctxt._8_4_ < '\x02') {
      return 0xffffffea;
    }
    iVar4 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_838,2);
    if (iVar4 < 1) {
      return 0xffffffea;
    }
    dlt_user_log_write_string(auStack_838,"Can not find extension");
    dlt_user_log_write_finish(auStack_838);
    return 0xffffffea;
  }
  iVar4 = strcmp(__s1,".tga");
  if (iVar4 == 0) {
    iVar4 = open(local_a74,0);
    if (iVar4 < 1) {
      if (protocol_dlt_ctxt._8_4_ == 0) {
        return 0xfffffff5;
      }
      if (*(char *)protocol_dlt_ctxt._8_4_ < '\x02') {
        return 0xfffffff5;
      }
      iVar4 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_838,2);
      if (iVar4 < 1) {
        return 0xfffffff5;
      }
      dlt_user_log_write_string(auStack_838,"Open path failed: ");
      dlt_user_log_write_string(auStack_838,local_a74);
      dlt_user_log_write_finish(auStack_838);
      return 0xfffffff5;
    }
  }
  else {
    iVar4 = __xstat(3,local_a74,&sStack_ad0);
    if (iVar4 != 0) {
      if ((protocol_dlt_ctxt._8_4_ != 0) && ('\x01' < *(char *)protocol_dlt_ctxt._8_4_)) {
        iVar4 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_838,2);
        if (0 < iVar4) {
          dlt_user_log_write_string(auStack_838,"Retrieve information on picture failed");
          dlt_user_log_write_finish(auStack_838);
        }
      }
      return 0xfffffff5;
    }
    if ((protocol_dlt_ctxt._8_4_ != 0) && ('\x03' < *(char *)protocol_dlt_ctxt._8_4_)) {
      iVar4 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_838,4);
      if (0 < iVar4) {
        dlt_user_log_write_string(auStack_838,"Convert picture from path: ");
        dlt_user_log_write_string(auStack_838,local_a74);
        dlt_user_log_write_finish(auStack_838);
      }
      if (((protocol_dlt_ctxt._8_4_ != 0) && ('\x03' < *(char *)protocol_dlt_ctxt._8_4_)) &&
         (iVar4 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_838,4), 0 < iVar4)) {
        dlt_user_log_write_string(auStack_838,"Convert picture size: ");
        dlt_user_log_write_int(auStack_838,sStack_ad0.st_size);
        dlt_user_log_write_finish(auStack_838);
      }
    }
    if (0x500000 < sStack_ad0.st_size) {
      if (protocol_dlt_ctxt._8_4_ == 0) {
        return 0xfffffff5;
      }
      if (*(char *)protocol_dlt_ctxt._8_4_ < '\x03') {
        return 0xfffffff5;
      }
      iVar4 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_838,3);
      if (iVar4 < 1) {
        return 0xfffffff5;
      }
      dlt_user_log_write_string
                (auStack_838,"Picture is greater than 5MB, skip converting due to RAM consumption");
      dlt_user_log_write_finish(auStack_838);
      return 0xfffffff5;
    }
    local_ae4[0] = '/';
    local_ae4[1] = 't';
    local_ae4[2] = 'm';
    local_ae4[3] = 'p';
    local_ae4[4] = '/';
    local_ae4[5] = 'p';
    local_ae4[6] = 'i';
    local_ae4[7] = 'c';
    local_ae4[8] = 't';
    local_ae4[9] = 'u';
    local_ae4[10] = 'r';
    local_ae4[0xb] = 'e';
    local_ae4[0xc] = '.';
    local_ae4[0xd] = 't';
    local_ae4[0xe] = 'g';
    local_ae4[0xf] = 'a';
    local_ad4 = local_ad4 & 0xffffff00;
    snprintf(local_978,0x140,"/usr/bin/convert -resize 300x300\\> \"%s\" %s",local_a74,local_ae4);
    if ((protocol_dlt_ctxt._8_4_ != 0) && ('\x03' < *(char *)protocol_dlt_ctxt._8_4_)) {
      iVar4 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_838,4);
      if (0 < iVar4) {
        dlt_user_log_write_string(auStack_838,"System call: ");
        dlt_user_log_write_string(auStack_838,local_978);
        dlt_user_log_write_finish(auStack_838);
      }
    }
    iVar4 = system(local_978);
    if (iVar4 != 0) {
      if (protocol_dlt_ctxt._8_4_ == 0) {
        return 0xfffffff5;
      }
      if (*(char *)protocol_dlt_ctxt._8_4_ < '\x02') {
        return 0xfffffff5;
      }
      iVar4 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_838,2);
      if (iVar4 < 1) {
        return 0xfffffff5;
      }
      dlt_user_log_write_string(auStack_838,"Syscall failed");
      dlt_user_log_write_finish(auStack_838);
      return 0xfffffff5;
    }
    iVar4 = open(local_ae4,0);
    if (iVar4 < 1) {
      if (protocol_dlt_ctxt._8_4_ == 0) {
        return 0xfffffff5;
      }
      if (*(char *)protocol_dlt_ctxt._8_4_ < '\x02') {
        return 0xfffffff5;
      }
      iVar4 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_838,2);
      if (iVar4 < 1) {
        return 0xfffffff5;
      }
      dlt_user_log_write_string(auStack_838,"Open path failed: ");
      dlt_user_log_write_string(auStack_838,local_ae4);
      dlt_user_log_write_finish(auStack_838);
      return 0xfffffff5;
    }
  }
  if (DAT_0001a76c == (void *)0x0) {
    DAT_0001a76c = malloc(0x41ec2);
    if (DAT_0001a76c == (void *)0x0) {
      if ((protocol_dlt_ctxt._8_4_ != 0) && ('\x03' < *(char *)protocol_dlt_ctxt._8_4_)) {
        iVar4 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_838,4);
        if (0 < iVar4) {
          dlt_user_log_write_string(auStack_838,"Failed to allocate mem for picture conversion");
          dlt_user_log_write_finish(auStack_838);
        }
      }
      return 0xfffffff4;
    }
    if ((protocol_dlt_ctxt._8_4_ != 0) && ('\x04' < *(char *)protocol_dlt_ctxt._8_4_)) {
      iVar6 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_838,5);
      if (0 < iVar6) {
        dlt_user_log_write_string(auStack_838,"Allocated for picture conversion: ");
        dlt_user_log_write_uint32(auStack_838,0x41ec2);
        dlt_user_log_write_finish(auStack_838);
      }
    }
  }
  uVar5 = FUN_0000c72c(iVar4,DAT_0001a76c,0x41ec2);
  if ((protocol_dlt_ctxt._8_4_ != 0) && ('\x03' < *(char *)protocol_dlt_ctxt._8_4_)) {
    iVar4 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_838,4);
    if (0 < iVar4) {
      dlt_user_log_write_string(auStack_838,"Picture size: ");
      dlt_user_log_write_uint32(auStack_838,uVar5);
      dlt_user_log_write_finish(auStack_838);
    }
  }
  remove(local_ae4);
  *(char *)(param_1 + 9) = (char)((uint)uVar5 >> 8);
  *(char *)(param_1 + 8) = (char)uVar5;
  uVar1 = DAT_0001a76c._1_1_;
  uVar2 = DAT_0001a76c._2_1_;
  uVar3 = DAT_0001a76c._3_1_;
  *(undefined1 *)(param_1 + 4) = DAT_0001a76c._0_1_;
  *(undefined1 *)(param_1 + 5) = uVar1;
  *(undefined1 *)(param_1 + 6) = uVar2;
  *(undefined1 *)(param_1 + 7) = uVar3;
  *(char *)(param_1 + 10) = (char)((uint)uVar5 >> 0x10);
  *(char *)(param_1 + 0xb) = (char)((uint)uVar5 >> 0x18);
  return 0;
}



//==== FUN_0000cfdc @ 0000cfdc size=440

void FUN_0000cfdc(undefined4 *param_1)

{
  undefined4 uVar1;
  int iVar2;
  int *piVar3;
  bool bVar4;
  undefined1 local_83c;
  undefined1 local_83b;
  undefined1 local_83a;
  undefined4 local_838;
  undefined4 local_834;
  undefined4 local_830;
  undefined1 auStack_828 [2072];
  
  local_83a = 0;
  local_834 = 0;
  local_83c = 1;
  local_83b = 1;
  iVar2 = ioctl(DAT_0001a6a0,0x40144641,&local_83c);
  if (iVar2 < 0) {
    if ((protocol_dlt_ctxt._8_4_ != 0) && ('\x01' < *(char *)protocol_dlt_ctxt._8_4_)) {
      iVar2 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_828,2);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_828,"Create chan not done: error:");
        piVar3 = __errno_location();
        dlt_user_log_write_int32(auStack_828,*piVar3);
        dlt_user_log_write_finish(auStack_828);
      }
    }
  }
  else {
    if ((protocol_dlt_ctxt._8_4_ != 0) && ('\x03' < *(char *)protocol_dlt_ctxt._8_4_)) {
      iVar2 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_828,4);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_828,"Create chan done");
        dlt_user_log_write_finish(auStack_828);
      }
    }
    uVar1 = protocol_dlt_ctxt._8_4_;
    bVar4 = protocol_dlt_ctxt._8_4_ != 0;
    *param_1 = local_838;
    param_1[1] = local_834;
    param_1[2] = local_830;
    if ((bVar4) && ('\x04' < *(char *)uVar1)) {
      iVar2 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_828,5);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_828,"Chan details: ch_id");
        dlt_user_log_write_uint32(auStack_828,*param_1);
        dlt_user_log_write_string(auStack_828," address: ");
        dlt_user_log_write_uint32(auStack_828,param_1[1]);
        dlt_user_log_write_string(auStack_828," size: ");
        dlt_user_log_write_uint32(auStack_828,param_1[2]);
        dlt_user_log_write_finish(auStack_828);
      }
    }
  }
  return;
}



//==== FUN_0000d1b4 @ 0000d1b4 size=1368

undefined4 FUN_0000d1b4(uint param_1,uint param_2,uint param_3)

{
  int iVar1;
  sigval_t sVar2;
  sigval_t local_980 [2];
  undefined4 local_978;
  code *local_974;
  sigval_t local_940 [2];
  undefined4 local_938;
  code *local_934;
  sigval_t local_900 [2];
  undefined4 local_8f8;
  code *local_8f4;
  sigval_t local_8c0 [2];
  undefined4 local_8b8;
  code *local_8b4;
  sigval_t local_880 [2];
  undefined4 local_878;
  code *local_874;
  undefined1 auStack_840 [2076];
  
  memset(local_980,0,0x40);
  memset(local_940,0,0x40);
  memset(local_900,0,0x40);
  memset(local_8c0,0,0x40);
  memset(local_880,0,0x40);
  if (((param_1 - 200 < 0x321) && (param_2 - 200 < 0x321)) && (param_3 - 200 < 0x321)) {
    interval_ET_frame._8_4_ = param_1 / 1000;
    interval_ET_generic._8_4_ = param_2 / 1000;
    interval_ack._8_4_ = param_3 / 1000;
    interval_ET_frame._12_4_ = (param_1 % 1000) * 1000000;
    interval_ET_generic._12_4_ = (param_2 % 1000) * 1000000;
    interval_ack._12_4_ = (param_3 % 1000) * 1000000;
  }
  else {
    if ((protocol_dlt_ctxt._8_4_ != 0) && ('\x01' < *(char *)protocol_dlt_ctxt._8_4_)) {
      iVar1 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_840,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_840,"Invalid timer value: ack: ");
        dlt_user_log_write_uint16(auStack_840,param_3);
        dlt_user_log_write_string(auStack_840," ET frame: ");
        dlt_user_log_write_uint16(auStack_840,param_1);
        dlt_user_log_write_string(auStack_840,"ET generic: ");
        dlt_user_log_write_uint16(auStack_840,param_2);
        dlt_user_log_write_string(auStack_840,"; Use default: ");
        dlt_user_log_write_uint16(auStack_840,200);
        dlt_user_log_write_finish(auStack_840);
      }
    }
    interval_ET_frame._8_4_ = 0;
    interval_ET_frame._12_4_ = 200000000;
    interval_ET_generic._8_4_ = 0;
    interval_ET_generic._12_4_ = 200000000;
    interval_ack._12_4_ = 200000000;
    interval_ack._8_4_ = 0;
  }
  sVar2.sival_int._1_3_ = 0;
  sVar2.sival_int._0_1_ = DAT_0001a6a4;
  if (sVar2.sival_int != 1) {
LAB_0000d368:
    if ((protocol_dlt_ctxt._8_4_ != 0) && ('\x03' < *(char *)protocol_dlt_ctxt._8_4_)) {
      iVar1 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_840,4);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_840,"All timers ok");
        dlt_user_log_write_finish(auStack_840);
      }
    }
    return 0;
  }
  local_980[0].sival_int = 0;
  local_8b4 = FUN_00010a58;
  local_974 = FUN_00010a58;
  local_934 = FUN_00010a58;
  local_8f4 = FUN_00010a58;
  local_874 = FUN_00010a58;
  local_8b8 = 2;
  local_978 = 2;
  local_938 = 2;
  local_8f8 = 2;
  local_878 = 2;
  local_940[0].sival_int = 2;
  local_8c0[0].sival_int = 4;
  local_880[0].sival_int = 3;
  local_900[0].sival_int = sVar2.sival_int;
  iVar1 = timer_create(1,(sigevent *)local_980,(timer_t *)&timer_media);
  if (iVar1 == 0) {
    iVar1 = timer_create(1,(sigevent *)local_940,(timer_t *)&timer_phone);
    if (iVar1 == 0) {
      iVar1 = timer_create(1,(sigevent *)local_900,(timer_t *)&timer_nav);
      if (iVar1 == 0) {
        iVar1 = timer_create(1,(sigevent *)local_8c0,(timer_t *)&timer_generic);
        if (iVar1 == 0) {
          iVar1 = timer_create(1,(sigevent *)local_880,(timer_t *)&timer_ack);
          if (iVar1 == 0) {
            DAT_0001a6a4 = 0;
            goto LAB_0000d368;
          }
          if ((protocol_dlt_ctxt._8_4_ != 0) && ('\x01' < *(char *)protocol_dlt_ctxt._8_4_)) {
            iVar1 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_840,2);
            if (0 < iVar1) {
              dlt_user_log_write_string(auStack_840,"Timer ack nok");
              dlt_user_log_write_finish(auStack_840);
            }
          }
        }
        else if ((protocol_dlt_ctxt._8_4_ != 0) && ('\x01' < *(char *)protocol_dlt_ctxt._8_4_)) {
          iVar1 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_840,2);
          if (0 < iVar1) {
            dlt_user_log_write_string(auStack_840,"Timer generic nok");
            dlt_user_log_write_finish(auStack_840);
          }
        }
      }
      else if ((protocol_dlt_ctxt._8_4_ != 0) && ('\x01' < *(char *)protocol_dlt_ctxt._8_4_)) {
        iVar1 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_840,2);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_840,"Timer nav nok");
          dlt_user_log_write_finish(auStack_840);
        }
      }
    }
    else if ((protocol_dlt_ctxt._8_4_ != 0) && ('\x01' < *(char *)protocol_dlt_ctxt._8_4_)) {
      iVar1 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_840,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_840,"Timer phone nok");
        dlt_user_log_write_finish(auStack_840);
      }
    }
  }
  else if ((protocol_dlt_ctxt._8_4_ != 0) && ('\x01' < *(char *)protocol_dlt_ctxt._8_4_)) {
    iVar1 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_840,2);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_840,"Timer media nok");
      dlt_user_log_write_finish(auStack_840);
    }
  }
  return 0xfffffff4;
}



//==== FUN_0000d764 @ 0000d764 size=768

undefined4 FUN_0000d764(int param_1,int param_2,uint param_3)

{
  char cVar1;
  int iVar2;
  itimerspec local_848;
  undefined1 auStack_838 [2076];
  
  local_848.it_interval.tv_sec = 0;
  local_848.it_interval.tv_nsec = 0;
  local_848.it_value.tv_sec = 0;
  local_848.it_value.tv_nsec = 0;
  if (param_1 == 0) {
    if (DAT_0001a770 == param_3) {
      if (param_2 != 1) {
        cVar1 = DAT_0001a770 + 1;
        protocol_state._12_4_ = 1;
        timer_settime(timer_ack,0,&local_848,(itimerspec *)0x0);
        DAT_0001a771 = 0;
        DAT_0001a770 = cVar1;
        return 0;
      }
      protocol_state._12_4_ = 2;
      if ((protocol_dlt_ctxt._8_4_ != 0) && ('\x01' < *(char *)protocol_dlt_ctxt._8_4_)) {
        iVar2 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_838);
        if (0 < iVar2) {
          dlt_user_log_write_string(auStack_838,"Ack timeout: resend frame: ");
          dlt_user_log_write_int32(auStack_838,protocol_state._4_4_);
          dlt_user_log_write_string(auStack_838," retry number:");
          dlt_user_log_write_uint8(auStack_838,DAT_0001a771);
          dlt_user_log_write_finish(auStack_838);
        }
      }
      DAT_0001a771 = DAT_0001a771 + 1;
      if (DAT_0001a771 < 3) {
        return 0;
      }
      if ((protocol_dlt_ctxt._8_4_ != 0) && ('\x01' < *(char *)protocol_dlt_ctxt._8_4_)) {
        iVar2 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_838,2);
        if (0 < iVar2) {
          dlt_user_log_write_string(auStack_838,"Maximum retry count reached; consider frame ok");
          dlt_user_log_write_finish(auStack_838);
        }
      }
      DAT_0001a770 = DAT_0001a770 + 1;
      DAT_0001a771 = 0;
      protocol_state._12_4_ = 1;
      return 0;
    }
    if ((protocol_dlt_ctxt._8_4_ != 0) && ('\x01' < *(char *)protocol_dlt_ctxt._8_4_)) {
      iVar2 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_838,2);
      if (0 < iVar2) {
        dlt_user_log_write_string
                  (auStack_838,"Ack received with invalid session count - expected: ");
        dlt_user_log_write_uint8(auStack_838,DAT_0001a770);
        dlt_user_log_write_string(auStack_838," received: ");
        dlt_user_log_write_uint8(auStack_838,param_3);
        dlt_user_log_write_finish(auStack_838);
      }
    }
  }
  else if (param_1 == 1) {
    if ((protocol_dlt_ctxt._8_4_ != 0) && ('\x01' < *(char *)protocol_dlt_ctxt._8_4_)) {
      iVar2 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_838,2);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_838,"Handle retransmit for frame: ");
        dlt_user_log_write_int32(auStack_838,param_3);
        dlt_user_log_write_finish(auStack_838);
      }
    }
    protocol_state._12_4_ = 1;
    protocol_state[0x15] = 1;
    protocol_state._4_4_ = param_3;
    timer_settime(timer_ack,0,&local_848,(itimerspec *)0x0);
    DAT_0001a771 = 0;
    return 0;
  }
  return 0xffffffea;
}



//==== FUN_0000da9c @ 0000da9c size=292

ssize_t FUN_0000da9c(int param_1,void *param_2,size_t param_3)

{
  int iVar1;
  ssize_t sVar2;
  char local_858 [32];
  undefined1 auStack_838 [2076];
  
  sVar2 = 0;
  local_858[0x10] = '\0';
  local_858[0x11] = '\0';
  local_858[0x12] = '\0';
  local_858[0x13] = '\0';
  local_858[0x14] = '\0';
  local_858[0x15] = '\0';
  local_858[0x16] = '\0';
  local_858[0x17] = '\0';
  local_858[0x18] = '\0';
  local_858[0x19] = '\0';
  local_858[0x1a] = '\0';
  local_858[0x1b] = '\0';
  local_858[0] = '\0';
  local_858[1] = '\0';
  local_858[2] = '\0';
  local_858[3] = '\0';
  local_858[4] = '\0';
  local_858[5] = '\0';
  local_858[6] = '\0';
  local_858[7] = '\0';
  local_858[8] = '\0';
  local_858[9] = '\0';
  local_858[10] = '\0';
  local_858[0xb] = '\0';
  local_858[0x1c] = '\0';
  local_858[0x1d] = '\0';
  local_858[0xc] = '\0';
  local_858[0xd] = '\0';
  local_858[0xe] = '\0';
  local_858[0xf] = '\0';
  if (param_2 == (void *)0x0) {
    sVar2 = -0x16;
  }
  else {
    snprintf(local_858,0x1e,"%s_%d","/tmp/writing_fifo",param_1);
    iVar1 = open(local_858,0x42,0x1a4);
    if (0 < iVar1) {
      sVar2 = write(iVar1,param_2,param_3);
      close(iVar1);
    }
    if ((protocol_dlt_ctxt._8_4_ != 0) && ('\x03' < *(char *)protocol_dlt_ctxt._8_4_)) {
      iVar1 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_838,4);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_838,"lvds frame:");
        dlt_user_log_write_string(auStack_838,local_858);
        dlt_user_log_write_string(auStack_838,"written");
        dlt_user_log_write_finish(auStack_838);
      }
    }
  }
  return sVar2;
}



//==== FUN_0000dbd8 @ 0000dbd8 size=216

undefined4 FUN_0000dbd8(void *param_1,void *param_2,size_t param_3,int param_4)

{
  int iVar1;
  int iVar2;
  ushort local_22;
  
  if ((param_2 == (void *)0x0 || param_1 == (void *)0x0) || (param_3 == 0)) {
    return 0xffffffea;
  }
  memcpy(param_1,param_2,param_3);
  iVar1 = FUN_0000bfe8(param_4);
  if (iVar1 == 0) {
    iVar1 = 0;
    do {
      iVar2 = iVar1 + 1;
      if (param_4 == *(int *)(&DAT_0001a664 + iVar1 * 3)) {
        local_22 = *(ushort *)(&DAT_0001a668 + iVar1 * 6) << 8 |
                   *(ushort *)(&DAT_0001a668 + iVar1 * 6) >> 8;
        memcpy((void *)((int)param_1 + param_3),&local_22,2);
        return 0;
      }
      iVar1 = iVar2;
    } while (iVar2 != 10);
  }
  else {
    FUN_0000bf60(param_1,param_3 + 2);
  }
  return 0;
}



//==== FUN_0000dcb4 @ 0000dcb4 size=176

undefined4 FUN_0000dcb4(undefined1 *param_1,uint param_2,uint param_3)

{
  undefined4 uVar1;
  undefined1 *puVar2;
  int iVar3;
  uint uVar4;
  int iVar5;
  
  uVar4 = (uint)((ulonglong)param_2 * 0x2aaaaaaab >> 0x21);
  if (param_1 == (undefined1 *)0x0) {
    uVar1 = 0xffffffea;
  }
  else {
    if ((((param_3 & 3) != 3) && ((param_3 & 3) != 0)) && (((param_3 - 1) + uVar4 & 3) - 2 < 2)) {
      uVar4 = uVar4 + 1;
    }
    if (param_2 != 0) {
      puVar2 = param_1 + param_2;
      iVar5 = 0;
      do {
        if ((((param_3 - 1) + uVar4) - iVar5 & 3) == 3) {
          iVar3 = (uVar4 - 1) - iVar5;
          iVar5 = iVar5 + 1;
          param_1[iVar3] = 0;
        }
        iVar3 = (uVar4 - 1) - iVar5;
        puVar2 = puVar2 + -1;
        iVar5 = iVar5 + 1;
        param_1[iVar3] = *puVar2;
      } while (puVar2 != param_1);
    }
    uVar1 = 0;
  }
  return uVar1;
}



//==== FUN_0000dd64 @ 0000dd64 size=296

undefined4 FUN_0000dd64(void *param_1,undefined4 param_2)

{
  undefined4 uVar1;
  int iVar2;
  undefined1 auStack_830 [2076];
  
  if (param_1 == (void *)0x0) {
    uVar1 = 0xffffffea;
  }
  else {
    if (((protocol_dlt_ctxt._8_4_ != 0) && ('\x04' < *(char *)protocol_dlt_ctxt._8_4_)) &&
       (iVar2 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_830,5), 0 < iVar2)) {
      dlt_user_log_write_string(auStack_830,"Add parent header: parent: ");
      dlt_user_log_write_int32(auStack_830,param_2);
      dlt_user_log_write_string(auStack_830," session_counter: ");
      dlt_user_log_write_uint8(auStack_830,DAT_0001a770);
      dlt_user_log_write_string(auStack_830," metadata : ");
      dlt_user_log_write_raw(auStack_830,&metadata,3);
      dlt_user_log_write_finish(auStack_830);
    }
    memcpy(param_1,&metadata,3);
    *(char *)((int)param_1 + 4) = (char)param_2;
    *(undefined1 *)((int)param_1 + 3) = DAT_0001a770;
    FUN_0000bf60((int)param_1 + 3,4);
    FUN_0000dcb4(param_1,7,0);
    uVar1 = 0;
  }
  return uVar1;
}



//==== FUN_0000deac @ 0000deac size=756

uint FUN_0000deac(int param_1)

{
  uint uVar1;
  int iVar2;
  int *piVar3;
  int iVar4;
  undefined1 auStack_840 [2076];
  
  iVar4 = 0;
  FUN_0000dd64((undefined4)nav_lvds,3);
  ch_info_nav._16_4_ = 0x15f9b4;
  do {
    iVar4 = iVar4 + 1;
    if (((protocol_dlt_ctxt._8_4_ != 0) && ('\x03' < *(char *)protocol_dlt_ctxt._8_4_)) &&
       (iVar2 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_840,4), 0 < iVar2)) {
      dlt_user_log_write_string(auStack_840,"KPI_Perf_Export_04: Transmit nav started");
      dlt_user_log_write_finish(auStack_840);
    }
    uVar1 = ioctl(DAT_0001a6a0,0x40144643,ch_info_nav);
    if (((protocol_dlt_ctxt._8_4_ != 0) && ('\x03' < *(char *)protocol_dlt_ctxt._8_4_)) &&
       (iVar2 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_840,4), 0 < iVar2)) {
      dlt_user_log_write_string(auStack_840,"KPI_Perf_Export_04: Transmit nav end");
      dlt_user_log_write_finish(auStack_840);
    }
    usleep(80000);
  } while (((uint)(iVar4 < 3) & uVar1 >> 0x1f) != 0);
  if ((int)uVar1 < 0) {
    if ((protocol_dlt_ctxt._8_4_ != 0) && ('\x01' < *(char *)protocol_dlt_ctxt._8_4_)) {
      iVar4 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_840,2);
      if (0 < iVar4) {
        dlt_user_log_write_string(auStack_840,"Transmit nav not done: error:");
        piVar3 = __errno_location();
        dlt_user_log_write_int32(auStack_840,*piVar3);
        dlt_user_log_write_finish(auStack_840);
      }
    }
    protocol_state[0x16] = 1;
    if (protocol_state._16_4_ == 4) {
      protocol_state._12_4_ = 1;
      protocol_state._4_4_ = 3;
    }
    else {
      nav_lvds._5_1_ = 1;
      FUN_0000c110(1);
    }
  }
  else if (param_1 != 0) {
    nav_lvds._4_1_ = 0;
    protocol_state[0x14] = 0;
    protocol_state._12_4_ = 0;
    protocol_state._4_4_ = 3;
    protocol_state[0x16] = 1;
    timer_settime(timer_nav,0,(itimerspec *)interval_ET_frame,(itimerspec *)0x0);
    timer_settime(timer_generic,0,(itimerspec *)interval_ET_generic,(itimerspec *)0x0);
    timer_settime(timer_ack,0,(itimerspec *)interval_ack,(itimerspec *)0x0);
  }
  if (write_in_tmp != '\x01') {
    return uVar1;
  }
  FUN_0000da9c(DAT_0001a774,(undefined4)nav_lvds,0x15f9b4);
  DAT_0001a774 = DAT_0001a774 + 1;
  if (0x1e < DAT_0001a774) {
    DAT_0001a774 = 0;
  }
  return uVar1;
}



//==== FUN_0000e1e4 @ 0000e1e4 size=756

uint FUN_0000e1e4(int param_1)

{
  uint uVar1;
  int iVar2;
  int *piVar3;
  int iVar4;
  undefined1 auStack_840 [2076];
  
  iVar4 = 0;
  FUN_0000dd64((undefined4)phone_lvds,2);
  ch_info_phone._16_4_ = 0xaffc5;
  do {
    iVar4 = iVar4 + 1;
    if (((protocol_dlt_ctxt._8_4_ != 0) && ('\x03' < *(char *)protocol_dlt_ctxt._8_4_)) &&
       (iVar2 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_840,4), 0 < iVar2)) {
      dlt_user_log_write_string(auStack_840,"KPI_Perf_Export_04: Transmit phone started");
      dlt_user_log_write_finish(auStack_840);
    }
    uVar1 = ioctl(DAT_0001a6a0,0x40144643,ch_info_phone);
    if (((protocol_dlt_ctxt._8_4_ != 0) && ('\x03' < *(char *)protocol_dlt_ctxt._8_4_)) &&
       (iVar2 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_840,4), 0 < iVar2)) {
      dlt_user_log_write_string(auStack_840,"KPI_Perf_Export_04: Transmit phone end");
      dlt_user_log_write_finish(auStack_840);
    }
    usleep(80000);
  } while (((uint)(iVar4 < 3) & uVar1 >> 0x1f) != 0);
  if ((int)uVar1 < 0) {
    if ((protocol_dlt_ctxt._8_4_ != 0) && ('\x01' < *(char *)protocol_dlt_ctxt._8_4_)) {
      iVar4 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_840,2);
      if (0 < iVar4) {
        dlt_user_log_write_string(auStack_840,"Transmit phone not done: error:");
        piVar3 = __errno_location();
        dlt_user_log_write_int32(auStack_840,*piVar3);
        dlt_user_log_write_finish(auStack_840);
      }
    }
    protocol_state[0x16] = 1;
    if (protocol_state._16_4_ == 4) {
      protocol_state._12_4_ = 1;
      protocol_state._4_4_ = 2;
    }
    else {
      phone_lvds._5_1_ = 1;
      FUN_0000c110(1);
    }
  }
  else if (param_1 != 0) {
    phone_lvds._4_1_ = 0;
    protocol_state[0x14] = 0;
    protocol_state._12_4_ = 0;
    protocol_state._4_4_ = 2;
    protocol_state[0x16] = 1;
    timer_settime(timer_phone,0,(itimerspec *)interval_ET_frame,(itimerspec *)0x0);
    timer_settime(timer_generic,0,(itimerspec *)interval_ET_generic,(itimerspec *)0x0);
    timer_settime(timer_ack,0,(itimerspec *)interval_ack,(itimerspec *)0x0);
  }
  if (write_in_tmp != '\x01') {
    return uVar1;
  }
  FUN_0000da9c(DAT_0001a774,(undefined4)phone_lvds,0xaffc5);
  DAT_0001a774 = DAT_0001a774 + 1;
  if (0x1e < DAT_0001a774) {
    DAT_0001a774 = 0;
  }
  return uVar1;
}



//==== FUN_0000e51c @ 0000e51c size=744

uint FUN_0000e51c(int param_1)

{
  uint uVar1;
  int iVar2;
  int *piVar3;
  int iVar4;
  undefined1 auStack_840 [2076];
  
  iVar4 = 0;
  FUN_0000dd64((undefined4)media_lvds,1);
  ch_info_media._16_4_ = 0x15fc92;
  do {
    iVar4 = iVar4 + 1;
    if (((protocol_dlt_ctxt._8_4_ != 0) && ('\x03' < *(char *)protocol_dlt_ctxt._8_4_)) &&
       (iVar2 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_840,4), 0 < iVar2)) {
      dlt_user_log_write_string(auStack_840,"KPI_Perf_Export_04: Transmit media started");
      dlt_user_log_write_finish(auStack_840);
    }
    uVar1 = ioctl(DAT_0001a6a0,0x40144643,ch_info_media);
    if (((protocol_dlt_ctxt._8_4_ != 0) && ('\x03' < *(char *)protocol_dlt_ctxt._8_4_)) &&
       (iVar2 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_840,4), 0 < iVar2)) {
      dlt_user_log_write_string(auStack_840,"KPI_Perf_Export_04: Transmit media end");
      dlt_user_log_write_finish(auStack_840);
    }
    usleep(80000);
  } while (((uint)(iVar4 < 3) & uVar1 >> 0x1f) != 0);
  if ((int)uVar1 < 0) {
    if ((protocol_dlt_ctxt._8_4_ != 0) && ('\x01' < *(char *)protocol_dlt_ctxt._8_4_)) {
      iVar4 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_840,2);
      if (0 < iVar4) {
        dlt_user_log_write_string(auStack_840,"Transmit media not done: error:");
        piVar3 = __errno_location();
        dlt_user_log_write_int32(auStack_840,*piVar3);
        dlt_user_log_write_finish(auStack_840);
      }
    }
    protocol_state[0x16] = 1;
    if (protocol_state._16_4_ == 4) {
      protocol_state._12_4_ = 1;
      protocol_state._4_4_ = 1;
    }
    else {
      media_lvds._5_1_ = 1;
      FUN_0000c110(1);
    }
  }
  else if (param_1 != 0) {
    media_lvds._4_1_ = 0;
    protocol_state[0x14] = 0;
    protocol_state._12_4_ = 0;
    protocol_state._4_4_ = 1;
    protocol_state[0x16] = 1;
    timer_settime(timer_media,0,(itimerspec *)interval_ET_frame,(itimerspec *)0x0);
    timer_settime(timer_generic,0,(itimerspec *)interval_ET_generic,(itimerspec *)0x0);
    timer_settime(timer_ack,0,(itimerspec *)interval_ack,(itimerspec *)0x0);
  }
  if (write_in_tmp != '\x01') {
    return uVar1;
  }
  FUN_0000da9c(DAT_0001a774,(undefined4)media_lvds,0x15fc92);
  DAT_0001a774 = DAT_0001a774 + 1;
  if (0x1e < DAT_0001a774) {
    DAT_0001a774 = 0;
  }
  return uVar1;
}



//==== FUN_0000e848 @ 0000e848 size=492

undefined4 FUN_0000e848(uint param_1,int param_2)

{
  byte *pbVar1;
  undefined1 *puVar2;
  undefined4 uVar3;
  int iVar4;
  int iVar5;
  uint local_834;
  undefined1 auStack_830 [2076];
  
  if (param_2 == 0) {
    uVar3 = 0xffffffea;
  }
  else {
    iVar4 = 0;
    iVar5 = 0;
    while (pbVar1 = &DAT_0001a778 + iVar4, iVar4 = iVar4 + 10, local_834 = param_1,
          *pbVar1 != param_1) {
      iVar5 = iVar5 + 1;
      if (iVar5 == 0x26) {
        if ((protocol_dlt_ctxt._8_4_ != 0) && ('\x01' < *(char *)protocol_dlt_ctxt._8_4_)) {
          iVar5 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_830,2);
          if (0 < iVar5) {
            dlt_user_log_write_string(auStack_830,"Unsuppress media object not found: ");
            dlt_user_log_write_raw(auStack_830,&local_834,1);
            dlt_user_log_write_finish(auStack_830);
          }
        }
        return 0xfffffffe;
      }
    }
    iVar5 = iVar5 * 10;
    puVar2 = *(undefined1 **)(&DAT_0001a779 + iVar5);
    uVar3 = *(undefined4 *)(&DAT_0001a77d + iVar5);
    iVar4 = 0;
    if (puVar2 != (undefined1 *)0x0) {
      *puVar2 = (char)param_1;
      puVar2[2] = (char)((uint)uVar3 >> 0x18);
      puVar2[4] = (char)((uint)uVar3 >> 8);
      puVar2[3] = (char)((uint)uVar3 >> 0x10);
      puVar2[5] = (char)uVar3;
      puVar2[6] = 0;
      puVar2[7] = 0;
      puVar2[8] = 0;
      puVar2[9] = 0;
      puVar2[1] = 0;
      FUN_0000bf60(puVar2,0xc);
      iVar4 = *(int *)(&DAT_0001a779 + iVar5);
    }
    FUN_0000dcb4(iVar4,0xc,iVar4 - param_2);
    if ((protocol_dlt_ctxt._8_4_ != 0) && ('\x04' < *(char *)protocol_dlt_ctxt._8_4_)) {
      iVar5 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_830,5);
      if (0 < iVar5) {
        dlt_user_log_write_string(auStack_830,"Unsuppress media object: ");
        dlt_user_log_write_raw(auStack_830,&local_834,1);
        dlt_user_log_write_finish(auStack_830);
      }
    }
    uVar3 = 0;
  }
  return uVar3;
}



//==== FUN_0000ea48 @ 0000ea48 size=168

void FUN_0000ea48(void)

{
  int iVar1;
  undefined1 auStack_828 [2076];
  
  if (((protocol_dlt_ctxt._8_4_ != 0) && ('\x03' < *(char *)protocol_dlt_ctxt._8_4_)) &&
     (iVar1 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_828,4), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_828,"Suppress nav frame");
    dlt_user_log_write_finish(auStack_828);
  }
  FUN_0000e848(0x39,(undefined4)nav_lvds);
  FUN_0000e848(0x40,(undefined4)nav_lvds);
  FUN_0000e848(0x41,(undefined4)nav_lvds);
  FUN_0000e848(0x42,(undefined4)nav_lvds);
  return;
}



//==== FUN_0000eb00 @ 0000eb00 size=276

void FUN_0000eb00(void)

{
  int iVar1;
  undefined1 auStack_828 [2076];
  
  if (((protocol_dlt_ctxt._8_4_ != 0) && ('\x03' < *(char *)protocol_dlt_ctxt._8_4_)) &&
     (iVar1 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_828,4), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_828,"Suppress phone frame");
    dlt_user_log_write_finish(auStack_828);
  }
  FUN_0000e848(0x25,(undefined4)phone_lvds);
  FUN_0000e848(0x26,(undefined4)phone_lvds);
  FUN_0000e848(0x27,(undefined4)phone_lvds);
  FUN_0000e848(0x28,(undefined4)phone_lvds);
  FUN_0000e848(0x29,(undefined4)phone_lvds);
  FUN_0000e848(0x30,(undefined4)phone_lvds);
  FUN_0000e848(0x31,(undefined4)phone_lvds);
  FUN_0000e848(0x32,(undefined4)phone_lvds);
  FUN_0000e848(0x44,(undefined4)phone_lvds);
  FUN_0000e848(0x43,(undefined4)phone_lvds);
  FUN_0000e848(0x38,(undefined4)phone_lvds);
  FUN_0000e848(0x36,(undefined4)phone_lvds);
  FUN_0000e848(0x37,(undefined4)phone_lvds);
  return;
}



//==== FUN_0000ec24 @ 0000ec24 size=228

void FUN_0000ec24(void)

{
  int iVar1;
  undefined1 auStack_828 [2076];
  
  if (((protocol_dlt_ctxt._8_4_ != 0) && ('\x03' < *(char *)protocol_dlt_ctxt._8_4_)) &&
     (iVar1 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_828,4), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_828,"Suppress radio objects in media frame");
    dlt_user_log_write_finish(auStack_828);
  }
  FUN_0000e848(0x15,(undefined4)media_lvds);
  FUN_0000e848(0x34,(undefined4)media_lvds);
  FUN_0000e848(0x19,(undefined4)media_lvds);
  FUN_0000e848(0x20,(undefined4)media_lvds);
  FUN_0000e848(0x21,(undefined4)media_lvds);
  FUN_0000e848(0x22,(undefined4)media_lvds);
  FUN_0000e848(0x23,(undefined4)media_lvds);
  FUN_0000e848(0x24,(undefined4)media_lvds);
  FUN_0000e848(0x35,(undefined4)media_lvds);
  return;
}



//==== FUN_0000ed18 @ 0000ed18 size=216

void FUN_0000ed18(void)

{
  int iVar1;
  undefined1 auStack_828 [2076];
  
  if (((protocol_dlt_ctxt._8_4_ != 0) && ('\x03' < *(char *)protocol_dlt_ctxt._8_4_)) &&
     (iVar1 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_828,4), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_828,"Suppress media objects in media frame");
    dlt_user_log_write_finish(auStack_828);
  }
  FUN_0000e848(4,(undefined4)media_lvds);
  FUN_0000e848(6,(undefined4)media_lvds);
  FUN_0000e848(7,(undefined4)media_lvds);
  FUN_0000e848(8,(undefined4)media_lvds);
  FUN_0000e848(9,(undefined4)media_lvds);
  FUN_0000e848(0x10,(undefined4)media_lvds);
  FUN_0000e848(0x11,(undefined4)media_lvds);
  FUN_0000e848(0x12,(undefined4)media_lvds);
  return;
}



//==== FUN_0000ee00 @ 0000ee00 size=1284

undefined4 FUN_0000ee00(uint *param_1)

{
  byte *pbVar1;
  uint *puVar2;
  undefined1 *puVar3;
  undefined4 uVar4;
  uint uVar5;
  int iVar6;
  int iVar7;
  uint extraout_r3;
  uint uVar8;
  uint uVar9;
  int iVar10;
  uint local_854;
  uint local_850;
  undefined4 local_84c;
  undefined4 local_848;
  undefined4 local_844;
  undefined1 auStack_840 [2076];
  
  if (param_1 == (uint *)0x0) {
    return 0xffffffea;
  }
  iVar10 = 0;
  uVar8 = 0;
  uVar9 = param_1[2];
  puVar2 = (uint *)param_1[1];
  local_854 = *param_1;
  local_850 = 0;
  local_84c = 0;
  local_848 = 0;
  local_844 = 0;
  while (pbVar1 = &DAT_0001a778 + iVar10, iVar10 = iVar10 + 10, local_854 != *pbVar1) {
    uVar8 = uVar8 + 1;
    if (uVar8 == 0x26) {
      if ((protocol_dlt_ctxt._8_4_ != 0) && ('\x01' < *(char *)protocol_dlt_ctxt._8_4_)) {
        iVar10 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_840,2);
        if (0 < iVar10) {
          dlt_user_log_write_string(auStack_840,"Object not found: ");
          dlt_user_log_write_raw(auStack_840,&local_854,1);
          dlt_user_log_write_finish(auStack_840);
        }
      }
      return 0xfffffffe;
    }
  }
  iVar10 = FUN_0000bfe8(local_854);
  if (iVar10 == 0) {
    uVar5 = extraout_r3;
    if ((protocol_dlt_ctxt._8_4_ != 0) && ('\x05' < *(char *)protocol_dlt_ctxt._8_4_)) {
      iVar10 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_840,6);
      if (0 < iVar10) {
        dlt_user_log_write_string(auStack_840,"Add child object: type:");
        dlt_user_log_write_raw(auStack_840,&local_854,1);
        dlt_user_log_write_string(auStack_840,"size: ");
        dlt_user_log_write_int32(auStack_840,uVar9);
        dlt_user_log_write_string(auStack_840," picture content");
        dlt_user_log_write_finish(auStack_840);
      }
      goto LAB_0000f120;
    }
  }
  else {
    if ((protocol_dlt_ctxt._8_4_ != 0) && ('\x05' < *(char *)protocol_dlt_ctxt._8_4_)) {
      iVar10 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_840,6);
      if (0 < iVar10) {
        dlt_user_log_write_string(auStack_840,"Add child object: type:");
        dlt_user_log_write_raw(auStack_840,&local_854,1);
        dlt_user_log_write_string(auStack_840,"size: ");
        dlt_user_log_write_int32(auStack_840,uVar9);
        dlt_user_log_write_string(auStack_840," data: ");
        dlt_user_log_write_raw(auStack_840,puVar2,uVar9 & 0xffff);
        dlt_user_log_write_finish(auStack_840);
      }
    }
    if (0x32 < uVar9) {
      if ((protocol_dlt_ctxt._8_4_ != 0) && ('\x03' < *(char *)protocol_dlt_ctxt._8_4_)) {
        iVar10 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_840,4);
        if (0 < iVar10) {
          dlt_user_log_write_string(auStack_840,"Received string is too long; truncate to:");
          dlt_user_log_write_int32(auStack_840,0x32);
          dlt_user_log_write_finish(auStack_840);
        }
      }
      iVar10 = 0x40;
      uVar9 = 0x32;
      uVar5 = local_854;
      goto LAB_0000ef40;
    }
LAB_0000f120:
    uVar5 = local_854;
  }
  iVar10 = uVar9 + 0xe;
LAB_0000ef40:
  iVar7 = uVar8 * 10;
  puVar3 = *(undefined1 **)(&DAT_0001a779 + iVar7);
  uVar4 = *(undefined4 *)(&DAT_0001a77d + iVar7);
  iVar6 = 0;
  if (puVar3 != (undefined1 *)0x0) {
    *puVar3 = (char)uVar5;
    puVar3[4] = (char)((uint)uVar4 >> 8);
    puVar3[2] = (char)((uint)uVar4 >> 0x18);
    puVar3[6] = (char)(uVar9 >> 0x18);
    puVar3[3] = (char)((uint)uVar4 >> 0x10);
    puVar3[5] = (char)uVar4;
    puVar3[7] = (char)(uVar9 >> 0x10);
    puVar3[8] = (char)(uVar9 >> 8);
    puVar3[9] = (char)uVar9;
    puVar3[1] = 0;
    FUN_0000bf60(puVar3,0xc);
    iVar6 = *(int *)(&DAT_0001a779 + iVar7);
  }
  if ((&DAT_0001a781)[uVar8 * 10] == '\x01') {
    if (uVar9 == 2) {
      local_850 = CONCAT22(local_850._2_2_,(ushort)*puVar2 << 8 | (ushort)*puVar2 >> 8);
    }
    else if (uVar9 == 4) {
      uVar5 = *puVar2;
      local_850 = uVar5 << 0x18 | (uVar5 >> 8 & 0xff) << 0x10 | (uVar5 >> 0x10 & 0xff) << 8 |
                  uVar5 >> 0x18;
    }
    FUN_0000dbd8(iVar6 + 0xc,&local_850,uVar9);
  }
  else {
    FUN_0000dbd8(iVar6 + 0xc,puVar2,uVar9);
  }
  if (uVar8 < 0x15) {
    iVar7 = 0x13c;
  }
  else if (uVar8 - 0x15 < 0xd) {
    iVar7 = 0xdc;
  }
  else {
    iVar7 = 0x134;
  }
  FUN_0000dcb4(*(int *)(&DAT_0001a779 + uVar8 * 10),iVar10,
               *(int *)(&DAT_0001a779 + uVar8 * 10) - **(int **)((int)&__DT_PLTGOT + iVar7));
  if ((protocol_dlt_ctxt._8_4_ != 0) && ('\x04' < *(char *)protocol_dlt_ctxt._8_4_)) {
    iVar10 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_840,5);
    if (0 < iVar10) {
      dlt_user_log_write_string(auStack_840,"Child object add ok");
      dlt_user_log_write_finish(auStack_840);
    }
  }
  return 0;
}



//==== FUN_0000f354 @ 0000f354 size=568

int FUN_0000f354(undefined4 *param_1)

{
  int iVar1;
  undefined4 extraout_r3;
  undefined4 local_1c;
  undefined4 local_18;
  undefined4 local_14;
  
  if (param_1 == (undefined4 *)0x0) {
    return -0x16;
  }
  local_1c = *param_1;
  iVar1 = FUN_0000bfe8(local_1c);
  if (iVar1 != 0) {
    local_18 = param_1[1];
    local_14 = param_1[2];
LAB_0000f3e0:
    FUN_0000ee00(&local_1c);
    return 0;
  }
  FUN_0000c630(extraout_r3);
  iVar1 = FUN_0000c81c(&local_1c,param_1);
  if (iVar1 == 0) goto LAB_0000f3e0;
  switch(local_1c) {
  case 3:
    goto LAB_0000f564;
  case 4:
    goto LAB_0000f564;
  case 5:
    break;
  case 6:
    break;
  case 7:
    break;
  case 8:
    break;
  case 9:
    break;
  case 10:
    break;
  case 0xb:
    break;
  case 0xc:
    break;
  case 0xd:
    break;
  case 0xe:
    break;
  case 0xf:
    break;
  case 0x10:
    break;
  case 0x11:
    break;
  case 0x12:
    break;
  case 0x13:
    break;
  case 0x14:
    break;
  case 0x15:
    goto LAB_0000f564;
  case 0x16:
    break;
  case 0x17:
    break;
  case 0x18:
    break;
  case 0x19:
    break;
  case 0x1a:
    break;
  case 0x1b:
    break;
  case 0x1c:
    break;
  case 0x1d:
    break;
  case 0x1e:
    break;
  case 0x1f:
    break;
  case 0x20:
    break;
  case 0x21:
    break;
  case 0x22:
    break;
  case 0x23:
LAB_0000f564:
    FUN_0000e848(local_1c,(undefined4)media_lvds);
    return iVar1;
  case 0x24:
    break;
  case 0x25:
    goto LAB_0000f54c;
  case 0x26:
    break;
  case 0x27:
    break;
  case 0x28:
    break;
  case 0x29:
    break;
  case 0x2a:
    break;
  case 0x2b:
    break;
  case 0x2c:
    break;
  case 0x2d:
    break;
  case 0x2e:
    break;
  case 0x2f:
    break;
  case 0x30:
    break;
  case 0x31:
    break;
  case 0x32:
    break;
  case 0x33:
    break;
  case 0x34:
    break;
  case 0x35:
    break;
  case 0x36:
    break;
  case 0x37:
    break;
  case 0x38:
    break;
  case 0x39:
    FUN_0000e848(0x39,(undefined4)nav_lvds);
    return iVar1;
  case 0x3a:
    break;
  case 0x3b:
    break;
  case 0x3c:
    break;
  case 0x3d:
    break;
  case 0x3e:
    break;
  case 0x3f:
    break;
  case 0x40:
    break;
  case 0x41:
    break;
  case 0x42:
    break;
  case 0x43:
    break;
  case 0x44:
LAB_0000f54c:
    FUN_0000e848(local_1c,(undefined4)phone_lvds);
    return iVar1;
  }
  return iVar1;
}



//==== FUN_0000f59c @ 0000f59c size=292

void FUN_0000f59c(int param_1)

{
  int iVar1;
  int iVar2;
  uint uVar3;
  uint local_84c;
  int local_848;
  uint local_844;
  undefined1 auStack_840 [2076];
  
  if ((&DAT_0001a714)[param_1] != '\0') {
    iVar2 = 0;
    uVar3 = 0;
    do {
      uVar3 = uVar3 + 1;
      iVar1 = (&DAT_0001a728)[param_1] + iVar2;
      local_84c = (uint)*(byte *)((&DAT_0001a728)[param_1] + iVar2);
      local_848 = iVar1 + 2;
      local_844 = (uint)*(byte *)(iVar1 + 1);
      if ((protocol_dlt_ctxt._8_4_ != 0) && ('\x04' < *(char *)protocol_dlt_ctxt._8_4_)) {
        iVar1 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_840,5);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_840,"Rebuild media frame: source:");
          dlt_user_log_write_int32(auStack_840,param_1);
          dlt_user_log_write_string(auStack_840," object_id: ");
          dlt_user_log_write_raw(auStack_840,(&DAT_0001a728)[param_1] + iVar2,1);
          dlt_user_log_write_finish(auStack_840);
        }
      }
      iVar2 = iVar2 + 0xfc;
      FUN_0000f354(&local_84c);
    } while (uVar3 < (byte)(&DAT_0001a714)[param_1]);
  }
  return;
}



//==== FUN_0000f6d4 @ 0000f6d4 size=864

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0000f6d4(uint param_1)

{
  int iVar1;
  uint uVar2;
  undefined1 local_839;
  undefined1 auStack_838 [2076];
  
  if (param_1 < 0x10) {
    local_839 = (&DAT_00010f40)[param_1];
  }
  else {
    local_839 = 0;
  }
  uVar2 = (uint)protocol_state[0x17] | ram0x0001a708 << 8;
  if ((protocol_dlt_ctxt._8_4_ != 0) && ('\x04' < *(char *)protocol_dlt_ctxt._8_4_)) {
    iVar1 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_838,5);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_838,"handle_source_change: ");
      dlt_user_log_write_int(auStack_838,param_1);
      dlt_user_log_write_finish(auStack_838);
    }
  }
  if (((protocol_state._16_4_ - 2 < 2) && (param_1 < 0x10)) &&
     ((1 << (param_1 & 0xff) & 0xbfffU) != 0)) {
    if ((protocol_dlt_ctxt._8_4_ != 0) && ('\x02' < *(char *)protocol_dlt_ctxt._8_4_)) {
      iVar1 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_838,3);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_838,"handle_source_change: sequence is in process: ");
        dlt_user_log_write_int(auStack_838,protocol_state._16_4_);
        dlt_user_log_write_finish(auStack_838);
      }
    }
    if (uVar2 == param_1) {
      DAT_0001a660 = 0x11;
      return;
    }
    DAT_0001a660 = param_1;
    return;
  }
  if (param_1 == uVar2) {
    return;
  }
  protocol_state[0x17] = (byte)param_1;
  register0x00000028 = ram0x0001a708 & 0xff000000 | param_1 >> 8;
  if ((protocol_dlt_ctxt._8_4_ != 0) && ('\x03' < *(char *)protocol_dlt_ctxt._8_4_)) {
    iVar1 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_838,4);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_838,"Source change: current: ");
      dlt_user_log_write_int32(auStack_838,(uint)protocol_state[0x17] | ram0x0001a708 << 8);
      dlt_user_log_write_string(auStack_838," old: ");
      dlt_user_log_write_int32(auStack_838,uVar2);
      dlt_user_log_write_finish(auStack_838);
    }
  }
  switch(param_1) {
  case 0:
    if (uVar2 == 0xd) goto LAB_0000f9cc;
    goto LAB_0000f7d4;
  case 1:
    break;
  case 2:
    break;
  case 3:
    break;
  case 4:
    break;
  case 5:
    break;
  case 6:
    break;
  case 7:
    break;
  case 8:
    break;
  case 9:
    break;
  case 10:
    break;
  case 0xb:
    break;
  case 0xc:
    break;
  case 0xd:
    FUN_0000c110(2);
    return;
  case 0xe:
  default:
    if (protocol_dlt_ctxt._8_4_ == 0) {
      return;
    }
    if (*(char *)protocol_dlt_ctxt._8_4_ < '\x02') {
      return;
    }
    iVar1 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_838,2);
    if (iVar1 < 1) {
      return;
    }
    dlt_user_log_write_string(auStack_838,"Invalid source received: ");
    dlt_user_log_write_finish(auStack_838);
    return;
  case 0xf:
    break;
  case 0x10:
    FUN_0000c110(4);
    return;
  }
  if (uVar2 == 0xd) {
LAB_0000f9cc:
    FUN_0000eb00();
    FUN_0000c110(3);
  }
  else if (uVar2 == 0) {
    FUN_0000ec24();
    FUN_0000c110(1);
  }
  else {
LAB_0000f7d4:
    FUN_0000ed18();
    FUN_0000c110(1);
  }
  FUN_0000c308((uint)protocol_state[0x17] | ram0x0001a708 << 8,1,&local_839,1);
  FUN_0000f59c((uint)protocol_state[0x17] | ram0x0001a708 << 8);
  media_lvds._5_1_ = 1;
  phone_lvds._5_1_ = 0;
  return;
}



//==== FUN_0000fa68 @ 0000fa68 size=3432

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 FUN_0000fa68(void)

{
  int iVar1;
  undefined4 uVar2;
  byte bVar3;
  uint uVar4;
  undefined1 local_84d;
  uint local_84c;
  undefined1 *local_848;
  uint local_844;
  undefined1 auStack_840 [2076];
  
  sem_wait((sem_t *)sem_sync);
  if ((protocol_state._12_4_ == 2) || (protocol_state[0x15] == '\x01')) {
    if (protocol_dlt_ctxt._8_4_ == 0) {
      if (protocol_state._4_4_ != 0) goto LAB_0000fe88;
LAB_00010384:
      uVar2 = 0xfffffff5;
      protocol_state[0x15] = '\0';
      goto LAB_00010258;
    }
    if (*(char *)protocol_dlt_ctxt._8_4_ < '\x06') {
      if (protocol_state._4_4_ == 0) {
LAB_00010344:
        if ('\x01' < *(char *)protocol_dlt_ctxt._8_4_) {
          iVar1 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_840,2);
          if (0 < iVar1) {
            dlt_user_log_write_string(auStack_840,"Resend for idle frame; cancel state");
            dlt_user_log_write_finish(auStack_840);
          }
        }
        goto LAB_00010384;
      }
    }
    else {
      iVar1 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_840,6);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_840,"Handle resend frame");
        dlt_user_log_write_finish(auStack_840);
      }
      if (protocol_state._4_4_ == 0) {
        if (protocol_dlt_ctxt._8_4_ == 0) goto LAB_00010384;
        goto LAB_00010344;
      }
    }
LAB_0000fe88:
    if (((((protocol_state._4_4_ != protocol_state._0_4_) && (protocol_state[0x16] == '\0')) &&
         (protocol_state[0x15] == '\x01')) &&
        ((protocol_state._8_4_ == 0 && (protocol_state._0_4_ != 0)))) &&
       ((protocol_state._8_4_ = protocol_state._0_4_, protocol_dlt_ctxt._8_4_ != 0 &&
        ('\x03' < *(char *)protocol_dlt_ctxt._8_4_)))) {
      iVar1 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_840,4);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_840,"Save frame to recover: ");
        dlt_user_log_write_int(auStack_840,protocol_state._8_4_);
        dlt_user_log_write_finish(auStack_840);
      }
    }
    protocol_state._0_4_ = protocol_state._4_4_;
    if (protocol_state._4_4_ == 2) {
      bVar3 = phone_lvds._4_1_;
LAB_00010228:
      if ((protocol_dlt_ctxt._8_4_ != 0) && ('\x03' < *(char *)protocol_dlt_ctxt._8_4_)) {
        iVar1 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_840,4);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_840,"next_frame = ");
          dlt_user_log_write_int(auStack_840,protocol_state._0_4_);
          dlt_user_log_write_string(auStack_840,"; last_frame= ");
          dlt_user_log_write_int(auStack_840,protocol_state._4_4_);
          dlt_user_log_write_string(auStack_840,"; exclusion_ok_generic= ");
          dlt_user_log_write_int(auStack_840,protocol_state[0x14]);
          dlt_user_log_write_string(auStack_840,"; exclusion_frame_ok= ");
          dlt_user_log_write_int(auStack_840,bVar3);
          dlt_user_log_write_finish(auStack_840);
        }
      }
      if ((protocol_state[0x14] == '\x01') && (bVar3 == 1)) {
        uVar2 = 0;
        protocol_state[0x15] = '\0';
        goto LAB_00010258;
      }
    }
    else {
      if (protocol_state._4_4_ == 3) {
        bVar3 = nav_lvds._4_1_;
        goto LAB_00010228;
      }
      if (protocol_state._4_4_ == 1) {
        bVar3 = media_lvds._4_1_;
        goto LAB_00010228;
      }
      protocol_state[0x15] = '\0';
      if ((protocol_dlt_ctxt._8_4_ != 0) && ('\x01' < *(char *)protocol_dlt_ctxt._8_4_)) {
        iVar1 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_840,2);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_840,"Resend for non valid frame; cancel state");
          dlt_user_log_write_finish(auStack_840);
        }
        bVar3 = 0;
        goto LAB_00010228;
      }
    }
    uVar2 = 0xfffffff5;
LAB_00010258:
    sem_post((sem_t *)sem_sync);
    return uVar2;
  }
  if (protocol_state._8_4_ == 0) goto LAB_0000fba8;
  if ((protocol_dlt_ctxt._8_4_ != 0) && ('\x03' < *(char *)protocol_dlt_ctxt._8_4_)) {
    iVar1 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_840,4);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_840,"Handle recover frame: ");
      dlt_user_log_write_int(auStack_840,protocol_state._8_4_);
      dlt_user_log_write_finish(auStack_840);
    }
  }
  protocol_state._0_4_ = 0;
  if (protocol_state._8_4_ == 2) {
    iVar1 = 0xdc;
LAB_0000fb4c:
    *(undefined1 *)(*(int *)((int)&__DT_PLTGOT + iVar1) + 5) = 1;
    FUN_0000c110(1);
  }
  else {
    if (protocol_state._8_4_ == 3) {
      iVar1 = 0x134;
      goto LAB_0000fb4c;
    }
    if (protocol_state._8_4_ == 1) {
      media_lvds._5_1_ = '\x01';
      FUN_0000c110(1);
    }
    else if ((protocol_dlt_ctxt._8_4_ != 0) && ('\x01' < *(char *)protocol_dlt_ctxt._8_4_)) {
      iVar1 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_840,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_840,"Unexpected frame to recover");
        dlt_user_log_write_finish(auStack_840);
      }
    }
  }
  protocol_state._8_4_ = 0;
LAB_0000fba8:
  do {
    switch(protocol_state._16_4_) {
    case (BADTYPE)0x1:
      if ((protocol_dlt_ctxt._8_4_ != 0) && ('\x03' < *(char *)protocol_dlt_ctxt._8_4_)) {
        iVar1 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_840,4);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_840,"ack= ");
          dlt_user_log_write_int(auStack_840,protocol_state._12_4_);
          dlt_user_log_write_string(auStack_840,"; exclusion_ok_generic= ");
          dlt_user_log_write_int(auStack_840,protocol_state[0x14]);
          dlt_user_log_write_string(auStack_840,"; media_lvds.exclusion_ok= ");
          dlt_user_log_write_int(auStack_840,media_lvds._4_1_);
          dlt_user_log_write_string(auStack_840,"; media_lvds.must_send= ");
          dlt_user_log_write_int(auStack_840,media_lvds._5_1_);
          dlt_user_log_write_string(auStack_840,"; phone_lvds.exclusion_ok= ");
          dlt_user_log_write_int(auStack_840,phone_lvds._4_1_);
          dlt_user_log_write_string(auStack_840,"; phone_lvds.must_send= ");
          dlt_user_log_write_int(auStack_840,phone_lvds._5_1_);
          dlt_user_log_write_string(auStack_840,"; nav_lvds.exclusion_ok= ");
          dlt_user_log_write_int(auStack_840,nav_lvds._4_1_);
          dlt_user_log_write_string(auStack_840,"; nav_lvds.must_send= ");
          dlt_user_log_write_int(auStack_840,nav_lvds._5_1_);
          dlt_user_log_write_finish(auStack_840);
        }
      }
      if (protocol_state._12_4_ != 1) goto switchD_0000fbb4_default;
      if (((media_lvds._5_1_ != '\0') || (phone_lvds._5_1_ != '\0')) || (nav_lvds._5_1_ != '\0')) {
        if (protocol_state[0x14] == '\x01') {
          if ((media_lvds._4_1_ == 1) && (media_lvds._5_1_ == '\x01')) {
            protocol_state._0_4_ = 1;
            protocol_state[0x16] = '\0';
            uVar2 = 0;
            media_lvds._5_1_ = '\0';
            goto LAB_0000fbdc;
          }
          if ((phone_lvds._4_1_ == 1) && (phone_lvds._5_1_ == '\x01')) {
            protocol_state[0x16] = '\0';
            uVar2 = 0;
            phone_lvds._5_1_ = '\0';
            protocol_state._0_4_ = 2;
            goto LAB_0000fbdc;
          }
          if ((nav_lvds._4_1_ == 1) && (nav_lvds._5_1_ == '\x01')) {
            protocol_state[0x16] = '\0';
            uVar2 = 0;
            nav_lvds._5_1_ = '\0';
            protocol_state._0_4_ = 3;
            goto LAB_0000fbdc;
          }
        }
        goto switchD_0000fbb4_default;
      }
      FUN_0000c110();
      if ((protocol_dlt_ctxt._8_4_ != 0) && ('\x04' < *(char *)protocol_dlt_ctxt._8_4_)) {
        iVar1 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_840,5);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_840,"End of sequence update frame");
          dlt_user_log_write_finish(auStack_840);
        }
      }
      break;
    case (BADTYPE)0x2:
      local_84d = 1;
      if (protocol_state._12_4_ != 1) goto switchD_0000fbb4_default;
      if (DAT_0001a6a6 < 3) {
        if (protocol_state[0x14] == '\0') goto switchD_0000fbb4_default;
        if ((phone_lvds._4_1_ == 1) && (DAT_0001a6a6 == 1)) {
          protocol_state._0_4_ = 2;
        }
        else {
          uVar4 = (uint)media_lvds._4_1_;
          if ((uVar4 != 1) || ((DAT_0001a6a6 != 2 || (protocol_state._4_4_ != 2))))
          goto switchD_0000fbb4_default;
          local_84c = uVar4;
          local_848 = &local_84d;
          local_844 = uVar4;
          FUN_0000ee00(&local_84c);
          FUN_0000c308((uint)protocol_state[0x17] | ram0x0001a708 << 8,1,&local_84d,1);
          protocol_state._0_4_ = 1;
        }
        protocol_state._12_4_ = 0;
        if ((protocol_dlt_ctxt._8_4_ != 0) && ('\x03' < *(char *)protocol_dlt_ctxt._8_4_)) {
          iVar1 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_840,4);
          if (0 < iVar1) {
            dlt_user_log_write_string(auStack_840,"Media phone sequence: next frame: ");
            dlt_user_log_write_int32(auStack_840,protocol_state._0_4_);
            dlt_user_log_write_finish(auStack_840);
          }
        }
        uVar2 = 0;
        DAT_0001a6a6 = DAT_0001a6a6 + 1;
        goto LAB_0000fbdc;
      }
      DAT_0001a6a6 = 1;
      FUN_0000c110(0);
      if ((protocol_dlt_ctxt._8_4_ != 0) && ('\x04' < *(char *)protocol_dlt_ctxt._8_4_)) {
        iVar1 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_840,5);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_840,"End of sequence media -> phone");
          dlt_user_log_write_finish(auStack_840);
        }
      }
      if (DAT_0001a660 != 0x11) {
        if ((protocol_dlt_ctxt._8_4_ != 0) && ('\x03' < *(char *)protocol_dlt_ctxt._8_4_)) {
          iVar1 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_840,4);
          if (0 < iVar1) {
            dlt_user_log_write_string(auStack_840,"Processing background source : ");
            dlt_user_log_write_int(auStack_840,DAT_0001a660);
            dlt_user_log_write_finish(auStack_840);
          }
        }
        FUN_0000f6d4(DAT_0001a660);
        DAT_0001a660 = 0x11;
      }
      break;
    case (BADTYPE)0x3:
      if (protocol_state._12_4_ != 1) goto switchD_0000fbb4_default;
      uVar4 = (uint)DAT_0001a6a6;
      if (uVar4 < 3) {
        if ((protocol_state[0x14] != '\0') &&
           (((media_lvds._4_1_ == 1 && (uVar4 == 1)) ||
            ((phone_lvds._4_1_ == 1 && ((uVar4 == 2 && (protocol_state._4_4_ == 1)))))))) {
          protocol_state._12_4_ = 0;
          protocol_state._0_4_ = uVar4;
          if ((protocol_dlt_ctxt._8_4_ != 0) && ('\x03' < *(char *)protocol_dlt_ctxt._8_4_)) {
            iVar1 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_840,4);
            if (0 < iVar1) {
              dlt_user_log_write_string(auStack_840,"Phone media sequence: next frame: ");
              dlt_user_log_write_int32(auStack_840,protocol_state._0_4_);
              dlt_user_log_write_finish(auStack_840);
            }
          }
          uVar2 = 0;
          DAT_0001a6a6 = DAT_0001a6a6 + 1;
          goto LAB_0000fbdc;
        }
        goto switchD_0000fbb4_default;
      }
      DAT_0001a6a6 = 1;
      FUN_0000c110(0);
      if ((protocol_dlt_ctxt._8_4_ != 0) && ('\x04' < *(char *)protocol_dlt_ctxt._8_4_)) {
        iVar1 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_840,5);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_840,"End of sequence phone -> media");
          dlt_user_log_write_finish(auStack_840);
        }
      }
      if (DAT_0001a660 != 0x11) {
        if ((protocol_dlt_ctxt._8_4_ != 0) && ('\x03' < *(char *)protocol_dlt_ctxt._8_4_)) {
          iVar1 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_840,4);
          if (0 < iVar1) {
            dlt_user_log_write_string(auStack_840,"Processing background source : ");
            dlt_user_log_write_int(auStack_840,DAT_0001a660);
            dlt_user_log_write_finish(auStack_840);
          }
        }
        FUN_0000f6d4(DAT_0001a660);
        DAT_0001a660 = 0x11;
      }
      break;
    case (BADTYPE)0x4:
      if (protocol_state._12_4_ != 1) goto switchD_0000fbb4_default;
      uVar4 = (uint)DAT_0001a6a5;
      if (uVar4 < 4) {
        if (protocol_state[0x14] == '\0') goto switchD_0000fbb4_default;
        if ((media_lvds._4_1_ == 1) && (uVar4 == 1)) {
          FUN_0000ed18();
          FUN_0000ec24();
          FUN_0000e848(5,(undefined4)media_lvds);
          FUN_0000e848(2,(undefined4)media_lvds);
          local_848 = &no_source;
          local_84c = uVar4;
          local_844 = uVar4;
          FUN_0000ee00(&local_84c);
          protocol_state._0_4_ = 1;
        }
        else if ((phone_lvds._4_1_ == 1) && (uVar4 == 2)) {
          FUN_0000eb00();
          protocol_state._0_4_ = 2;
        }
        else {
          if ((nav_lvds._4_1_ != 1) || (uVar4 != 3)) goto switchD_0000fbb4_default;
          FUN_0000ea48();
          protocol_state._0_4_ = 3;
        }
        protocol_state._12_4_ = 0;
        if ((protocol_dlt_ctxt._8_4_ != 0) && ('\x03' < *(char *)protocol_dlt_ctxt._8_4_)) {
          iVar1 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_840,4);
          if (0 < iVar1) {
            dlt_user_log_write_string(auStack_840,"Visual off sequence: next frame: ");
            dlt_user_log_write_int32(auStack_840,protocol_state._0_4_);
            dlt_user_log_write_finish(auStack_840);
          }
        }
        uVar2 = 0;
        DAT_0001a6a5 = DAT_0001a6a5 + 1;
        goto LAB_0000fbdc;
      }
      DAT_0001a6a5 = 1;
      FUN_0000c110(0);
      if ((protocol_dlt_ctxt._8_4_ != 0) && ('\x04' < *(char *)protocol_dlt_ctxt._8_4_)) {
        iVar1 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_840,5);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_840,"End of sequence visual off");
          dlt_user_log_write_finish(auStack_840);
        }
      }
      break;
    default:
switchD_0000fbb4_default:
      uVar2 = 0xfffffff5;
LAB_0000fbdc:
      sem_post((sem_t *)sem_sync);
      return uVar2;
    }
  } while( true );
}



//==== FUN_0001088c @ 0001088c size=424

void FUN_0001088c(void)

{
  int iVar1;
  int iVar2;
  undefined1 auStack_840 [2076];
  
  if ((protocol_dlt_ctxt._8_4_ != 0) && ('\x03' < *(char *)protocol_dlt_ctxt._8_4_)) {
    iVar2 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_840,4);
    if (0 < iVar2) {
      dlt_user_log_write_string(auStack_840,"Send thread started");
      dlt_user_log_write_finish(auStack_840);
    }
  }
  iVar2 = 0;
  do {
    while( true ) {
      sem_wait((sem_t *)sem_send);
      sem_wait((sem_t *)sem_sync);
      if (((protocol_dlt_ctxt._8_4_ != 0) && ('\x05' < *(char *)protocol_dlt_ctxt._8_4_)) &&
         (iVar1 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_840,6), 0 < iVar1)) {
        dlt_user_log_write_string(auStack_840,"Sem wait done; next frame is: ");
        dlt_user_log_write_int32(auStack_840,protocol_state._0_4_);
        dlt_user_log_write_string(auStack_840," session count is: ");
        dlt_user_log_write_uint8(auStack_840,DAT_0001a770);
        dlt_user_log_write_finish(auStack_840);
      }
      if (protocol_state._0_4_ != 0) break;
      sem_post((sem_t *)sem_sync);
    }
    if (protocol_state._0_4_ == 2) {
      iVar2 = FUN_0000e1e4(1);
    }
    else if (protocol_state._0_4_ == 3) {
      iVar2 = FUN_0000deac(1);
    }
    else if (protocol_state._0_4_ == 1) {
      iVar2 = FUN_0000e51c();
    }
    sem_post((sem_t *)sem_sync);
    if ((iVar2 < 0) && (iVar1 = FUN_0000fa68(), iVar1 == 0)) {
      sem_post((sem_t *)sem_send);
    }
  } while( true );
}



//==== FUN_00010a58 @ 00010a58 size=408

void FUN_00010a58(undefined4 param_1)

{
  int iVar1;
  undefined1 auStack_830 [2072];
  
  sem_wait((sem_t *)sem_sync);
  if (((protocol_dlt_ctxt._8_4_ != 0) && ('\x04' < *(char *)protocol_dlt_ctxt._8_4_)) &&
     (iVar1 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_830,5), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_830,"Timer cb: ");
    dlt_user_log_write_int32(auStack_830,param_1);
    dlt_user_log_write_finish(auStack_830);
  }
  switch(param_1) {
  case 0:
    media_lvds._4_1_ = 1;
    break;
  case 1:
    nav_lvds._4_1_ = 1;
    break;
  case 2:
    phone_lvds._4_1_ = 1;
    break;
  case 3:
    FUN_0000d764(0,no_dnh_ack != '\x01',DAT_0001a770);
    break;
  case 4:
    protocol_state[0x14] = 1;
  }
  sem_post((sem_t *)sem_sync);
  iVar1 = FUN_0000fa68();
  if (iVar1 == 0) {
    if (((protocol_dlt_ctxt._8_4_ != 0) && ('\x03' < *(char *)protocol_dlt_ctxt._8_4_)) &&
       (iVar1 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_830,4), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_830,"Sem post done timer cb");
      dlt_user_log_write_finish(auStack_830);
    }
    sem_post((sem_t *)sem_send);
  }
  return;
}



//==== FUN_00010c2c @ 00010c2c size=144

undefined1 FUN_00010c2c(uint param_1)

{
  int iVar1;
  undefined1 auStack_828 [2072];
  
  if (((protocol_dlt_ctxt._8_4_ != 0) && ('\x03' < *(char *)protocol_dlt_ctxt._8_4_)) &&
     (iVar1 = dlt_user_log_write_start(protocol_dlt_ctxt,auStack_828,4), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_828,"radio news type:");
    dlt_user_log_write_uint8(auStack_828,param_1);
    dlt_user_log_write_finish(auStack_828);
  }
  return radio_news_mapping[(param_1 & 0xf) * 4];
}



//==== FUN_00010ccc @ 00010ccc size=92

/* WARNING: Removing unreachable block (ram,0x00010cf8) */

void FUN_00010ccc(EVP_PKEY_CTX *param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  undefined4 *puVar2;
  
  _init(param_1);
  puVar2 = (undefined4 *)0x1a3bc;
  iVar1 = 0;
  do {
    iVar1 = iVar1 + 1;
    puVar2 = puVar2 + 1;
    (*(code *)*puVar2)(param_1,param_2,param_3,(code *)*puVar2,param_4);
  } while (iVar1 != 1);
  return;
}



//==== _fini @ 00010d34 size=8

void _fini(void)

{
  return;
}



