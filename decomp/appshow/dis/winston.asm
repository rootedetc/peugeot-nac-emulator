
firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/usr/bin/winston:	file format elf32-littlearm

Disassembly of section .init:

0000c48c <_init>:
    c48c:      	push	{r3, lr}
    c490:      	bl	0xcf58 <_start+0x3c>    @ imm = #0xac0
    c494:      	pop	{r3, pc}

Disassembly of section .plt:

0000c498 <.plt>:
    c498:      	str	lr, [sp, #-0x4]!
    c49c:      	ldr	lr, [pc, #0x4]          @ 0xc4a8 <.plt+0x10>
    c4a0:      	add	lr, pc, lr
    c4a4:      	ldr	pc, [lr, #0x8]!
    c4a8:      	andeq	pc, r1, r4, lsl #11

0000c4ac <open@plt>:
    c4ac:      	add	r12, pc, #0, #12
    c4b0:      	add	r12, r12, #126976
    c4b4:      	ldr	pc, [r12, #0x584]!

0000c4b8 <qsort@plt>:
    c4b8:      	add	r12, pc, #0, #12
    c4bc:      	add	r12, r12, #126976
    c4c0:      	ldr	pc, [r12, #0x57c]!

0000c4c4 <wl_shm_buffer_get_width@plt>:
    c4c4:      	add	r12, pc, #0, #12
    c4c8:      	add	r12, r12, #126976
    c4cc:      	ldr	pc, [r12, #0x574]!

0000c4d0 <wl_resource_get_client@plt>:
    c4d0:      	add	r12, pc, #0, #12
    c4d4:      	add	r12, r12, #126976
    c4d8:      	ldr	pc, [r12, #0x56c]!

0000c4dc <wl_shm_buffer_get_data@plt>:
    c4dc:      	add	r12, pc, #0, #12
    c4e0:      	add	r12, r12, #126976
    c4e4:      	ldr	pc, [r12, #0x564]!

0000c4e8 <png_get_valid@plt>:
    c4e8:      	add	r12, pc, #0, #12
    c4ec:      	add	r12, r12, #126976
    c4f0:      	ldr	pc, [r12, #0x55c]!

0000c4f4 <wl_client_post_no_memory@plt>:
    c4f4:      	add	r12, pc, #0, #12
    c4f8:      	add	r12, r12, #126976
    c4fc:      	ldr	pc, [r12, #0x554]!

0000c500 <abort@plt>:
    c500:      	add	r12, pc, #0, #12
    c504:      	add	r12, r12, #126976
    c508:      	ldr	pc, [r12, #0x54c]!

0000c50c <srand@plt>:
    c50c:      	add	r12, pc, #0, #12
    c510:      	add	r12, r12, #126976
    c514:      	ldr	pc, [r12, #0x544]!

0000c518 <png_set_expand_gray_1_2_4_to_8@plt>:
    c518:      	add	r12, pc, #0, #12
    c51c:      	add	r12, r12, #126976
    c520:      	ldr	pc, [r12, #0x53c]!

0000c524 <__strsep_g@plt>:
    c524:      	add	r12, pc, #0, #12
    c528:      	add	r12, r12, #126976
    c52c:      	ldr	pc, [r12, #0x534]!

0000c530 <memcmp@plt>:
    c530:      	add	r12, pc, #0, #12
    c534:      	add	r12, r12, #126976
    c538:      	ldr	pc, [r12, #0x52c]!

0000c53c <clock_gettime@plt>:
    c53c:      	add	r12, pc, #0, #12
    c540:      	add	r12, r12, #126976
    c544:      	ldr	pc, [r12, #0x524]!

0000c548 <__xstat@plt>:
    c548:      	add	r12, pc, #0, #12
    c54c:      	add	r12, r12, #126976
    c550:      	ldr	pc, [r12, #0x51c]!

0000c554 <__libc_start_main@plt>:
    c554:      	add	r12, pc, #0, #12
    c558:      	add	r12, r12, #126976
    c55c:      	ldr	pc, [r12, #0x514]!

0000c560 <wl_display_get_serial@plt>:
    c560:      	add	r12, pc, #0, #12
    c564:      	add	r12, r12, #126976
    c568:      	ldr	pc, [r12, #0x50c]!

0000c56c <png_create_info_struct@plt>:
    c56c:      	add	r12, pc, #0, #12
    c570:      	add	r12, r12, #126976
    c574:      	ldr	pc, [r12, #0x504]!

0000c578 <wl_list_insert_list@plt>:
    c578:      	add	r12, pc, #0, #12
    c57c:      	add	r12, r12, #126976
    c580:      	ldr	pc, [r12, #0x4fc]!

0000c584 <__gmon_start__@plt>:
    c584:      	add	r12, pc, #0, #12
    c588:      	add	r12, r12, #126976
    c58c:      	ldr	pc, [r12, #0x4f4]!

0000c590 <wl_list_init@plt>:
    c590:      	add	r12, pc, #0, #12
    c594:      	add	r12, r12, #126976
    c598:      	ldr	pc, [r12, #0x4ec]!

0000c59c <vsnprintf@plt>:
    c59c:      	add	r12, pc, #0, #12
    c5a0:      	add	r12, r12, #126976
    c5a4:      	ldr	pc, [r12, #0x4e4]!

0000c5a8 <wl_array_copy@plt>:
    c5a8:      	add	r12, pc, #0, #12
    c5ac:      	add	r12, r12, #126976
    c5b0:      	ldr	pc, [r12, #0x4dc]!

0000c5b4 <wl_resource_find_for_client@plt>:
    c5b4:      	add	r12, pc, #0, #12
    c5b8:      	add	r12, r12, #126976
    c5bc:      	ldr	pc, [r12, #0x4d4]!

0000c5c0 <wl_resource_get_destroy_listener@plt>:
    c5c0:      	add	r12, pc, #0, #12
    c5c4:      	add	r12, r12, #126976
    c5c8:      	ldr	pc, [r12, #0x4cc]!

0000c5cc <wl_resource_post_error@plt>:
    c5cc:      	add	r12, pc, #0, #12
    c5d0:      	add	r12, r12, #126976
    c5d4:      	ldr	pc, [r12, #0x4c4]!

0000c5d8 <strncpy@plt>:
    c5d8:      	add	r12, pc, #0, #12
    c5dc:      	add	r12, r12, #126976
    c5e0:      	ldr	pc, [r12, #0x4bc]!

0000c5e4 <fclose@plt>:
    c5e4:      	add	r12, pc, #0, #12
    c5e8:      	add	r12, r12, #126976
    c5ec:      	ldr	pc, [r12, #0x4b4]!

0000c5f0 <getenv@plt>:
    c5f0:      	add	r12, pc, #0, #12
    c5f4:      	add	r12, r12, #126976
    c5f8:      	ldr	pc, [r12, #0x4ac]!

0000c5fc <wl_resource_set_destructor@plt>:
    c5fc:      	add	r12, pc, #0, #12
    c600:      	add	r12, r12, #126976
    c604:      	ldr	pc, [r12, #0x4a4]!

0000c608 <strchr@plt>:
    c608:      	add	r12, pc, #0, #12
    c60c:      	add	r12, r12, #126976
    c610:      	ldr	pc, [r12, #0x49c]!

0000c614 <wl_resource_destroy@plt>:
    c614:      	add	r12, pc, #0, #12
    c618:      	add	r12, r12, #126976
    c61c:      	ldr	pc, [r12, #0x494]!

0000c620 <wl_event_loop_add_fd@plt>:
    c620:      	add	r12, pc, #0, #12
    c624:      	add	r12, r12, #126976
    c628:      	ldr	pc, [r12, #0x48c]!

0000c62c <calloc@plt>:
    c62c:      	add	r12, pc, #0, #12
    c630:      	add	r12, r12, #126976
    c634:      	ldr	pc, [r12, #0x484]!

0000c638 <png_get_IHDR@plt>:
    c638:      	add	r12, pc, #0, #12
    c63c:      	add	r12, r12, #126976
    c640:      	ldr	pc, [r12, #0x47c]!

0000c644 <wl_display_create@plt>:
    c644:      	add	r12, pc, #0, #12
    c648:      	add	r12, r12, #126976
    c64c:      	ldr	pc, [r12, #0x474]!

0000c650 <dlclose@plt>:
    c650:      	add	r12, pc, #0, #12
    c654:      	add	r12, r12, #126976
    c658:      	ldr	pc, [r12, #0x46c]!

0000c65c <wl_array_release@plt>:
    c65c:      	add	r12, pc, #0, #12
    c660:      	add	r12, r12, #126976
    c664:      	ldr	pc, [r12, #0x464]!

0000c668 <fopen@plt>:
    c668:      	add	r12, pc, #0, #12
    c66c:      	add	r12, r12, #126976
    c670:      	ldr	pc, [r12, #0x45c]!

0000c674 <wl_resource_get_user_data@plt>:
    c674:      	add	r12, pc, #0, #12
    c678:      	add	r12, r12, #126976
    c67c:      	ldr	pc, [r12, #0x454]!

0000c680 <memset@plt>:
    c680:      	add	r12, pc, #0, #12
    c684:      	add	r12, r12, #126976
    c688:      	ldr	pc, [r12, #0x44c]!

0000c68c <png_set_tRNS_to_alpha@plt>:
    c68c:      	add	r12, pc, #0, #12
    c690:      	add	r12, r12, #126976
    c694:      	ldr	pc, [r12, #0x444]!

0000c698 <wl_display_next_serial@plt>:
    c698:      	add	r12, pc, #0, #12
    c69c:      	add	r12, r12, #126976
    c6a0:      	ldr	pc, [r12, #0x43c]!

0000c6a4 <wl_display_run@plt>:
    c6a4:      	add	r12, pc, #0, #12
    c6a8:      	add	r12, r12, #126976
    c6ac:      	ldr	pc, [r12, #0x434]!

0000c6b0 <wl_shm_buffer_get@plt>:
    c6b0:      	add	r12, pc, #0, #12
    c6b4:      	add	r12, r12, #126976
    c6b8:      	ldr	pc, [r12, #0x42c]!

0000c6bc <__strndup@plt>:
    c6bc:      	add	r12, pc, #0, #12
    c6c0:      	add	r12, r12, #126976
    c6c4:      	ldr	pc, [r12, #0x424]!

0000c6c8 <__assert_fail@plt>:
    c6c8:      	add	r12, pc, #0, #12
    c6cc:      	add	r12, r12, #126976
    c6d0:      	ldr	pc, [r12, #0x41c]!

0000c6d4 <wl_list_remove@plt>:
    c6d4:      	add	r12, pc, #0, #12
    c6d8:      	add	r12, r12, #126976
    c6dc:      	ldr	pc, [r12, #0x414]!

0000c6e0 <wl_client_add_destroy_listener@plt>:
    c6e0:      	add	r12, pc, #0, #12
    c6e4:      	add	r12, r12, #126976
    c6e8:      	ldr	pc, [r12, #0x40c]!

0000c6ec <dlopen@plt>:
    c6ec:      	add	r12, pc, #0, #12
    c6f0:      	add	r12, r12, #126976
    c6f4:      	ldr	pc, [r12, #0x404]!

0000c6f8 <png_read_info@plt>:
    c6f8:      	add	r12, pc, #0, #12
    c6fc:      	add	r12, r12, #126976
    c700:      	ldr	pc, [r12, #0x3fc]!

0000c704 <mtdev_close@plt>:
    c704:      	add	r12, pc, #0, #12
    c708:      	add	r12, r12, #126976
    c70c:      	ldr	pc, [r12, #0x3f4]!

0000c710 <sqrt@plt>:
    c710:      	add	r12, pc, #0, #12
    c714:      	add	r12, r12, #126976
    c718:      	ldr	pc, [r12, #0x3ec]!

0000c71c <wl_display_get_event_loop@plt>:
    c71c:      	add	r12, pc, #0, #12
    c720:      	add	r12, r12, #126976
    c724:      	ldr	pc, [r12, #0x3e4]!

0000c728 <free@plt>:
    c728:      	add	r12, pc, #0, #12
    c72c:      	add	r12, r12, #126976
    c730:      	ldr	pc, [r12, #0x3dc]!

0000c734 <read@plt>:
    c734:      	add	r12, pc, #0, #12
    c738:      	add	r12, r12, #126976
    c73c:      	ldr	pc, [r12, #0x3d4]!

0000c740 <write@plt>:
    c740:      	add	r12, pc, #0, #12
    c744:      	add	r12, r12, #126976
    c748:      	ldr	pc, [r12, #0x3cc]!

0000c74c <wl_resource_set_implementation@plt>:
    c74c:      	add	r12, pc, #0, #12
    c750:      	add	r12, r12, #126976
    c754:      	ldr	pc, [r12, #0x3c4]!

0000c758 <getopt_long@plt>:
    c758:      	add	r12, pc, #0, #12
    c75c:      	add	r12, r12, #126976
    c760:      	ldr	pc, [r12, #0x3bc]!

0000c764 <png_get_rowbytes@plt>:
    c764:      	add	r12, pc, #0, #12
    c768:      	add	r12, r12, #126976
    c76c:      	ldr	pc, [r12, #0x3b4]!

0000c770 <wl_resource_instance_of@plt>:
    c770:      	add	r12, pc, #0, #12
    c774:      	add	r12, r12, #126976
    c778:      	ldr	pc, [r12, #0x3ac]!

0000c77c <wl_array_add@plt>:
    c77c:      	add	r12, pc, #0, #12
    c780:      	add	r12, r12, #126976
    c784:      	ldr	pc, [r12, #0x3a4]!

0000c788 <mtdev_get_abs_maximum@plt>:
    c788:      	add	r12, pc, #0, #12
    c78c:      	add	r12, r12, #126976
    c790:      	ldr	pc, [r12, #0x39c]!

0000c794 <fflush@plt>:
    c794:      	add	r12, pc, #0, #12
    c798:      	add	r12, r12, #126976
    c79c:      	ldr	pc, [r12, #0x394]!

0000c7a0 <png_init_io@plt>:
    c7a0:      	add	r12, pc, #0, #12
    c7a4:      	add	r12, r12, #126976
    c7a8:      	ldr	pc, [r12, #0x38c]!

0000c7ac <png_set_palette_to_rgb@plt>:
    c7ac:      	add	r12, pc, #0, #12
    c7b0:      	add	r12, r12, #126976
    c7b4:      	ldr	pc, [r12, #0x384]!

0000c7b8 <ioctl@plt>:
    c7b8:      	add	r12, pc, #0, #12
    c7bc:      	add	r12, r12, #126976
    c7c0:      	ldr	pc, [r12, #0x37c]!

0000c7c4 <mtdev_open@plt>:
    c7c4:      	add	r12, pc, #0, #12
    c7c8:      	add	r12, r12, #126976
    c7cc:      	ldr	pc, [r12, #0x374]!

0000c7d0 <strlen@plt>:
    c7d0:      	add	r12, pc, #0, #12
    c7d4:      	add	r12, r12, #126976
    c7d8:      	ldr	pc, [r12, #0x36c]!

0000c7dc <sscanf@plt>:
    c7dc:      	add	r12, pc, #0, #12
    c7e0:      	add	r12, r12, #126976
    c7e4:      	ldr	pc, [r12, #0x364]!

0000c7e8 <png_read_image@plt>:
    c7e8:      	add	r12, pc, #0, #12
    c7ec:      	add	r12, r12, #126976
    c7f0:      	ldr	pc, [r12, #0x35c]!

0000c7f4 <memcpy@plt>:
    c7f4:      	add	r12, pc, #0, #12
    c7f8:      	add	r12, r12, #126976
    c7fc:      	ldr	pc, [r12, #0x354]!

0000c800 <wl_resource_add_destroy_listener@plt>:
    c800:      	add	r12, pc, #0, #12
    c804:      	add	r12, r12, #126976
    c808:      	ldr	pc, [r12, #0x34c]!

0000c80c <getpwuid@plt>:
    c80c:      	add	r12, pc, #0, #12
    c810:      	add	r12, r12, #126976
    c814:      	ldr	pc, [r12, #0x344]!

0000c818 <wl_client_destroy@plt>:
    c818:      	add	r12, pc, #0, #12
    c81c:      	add	r12, r12, #126976
    c820:      	ldr	pc, [r12, #0x33c]!

0000c824 <wl_resource_create@plt>:
    c824:      	add	r12, pc, #0, #12
    c828:      	add	r12, r12, #126976
    c82c:      	ldr	pc, [r12, #0x334]!

0000c830 <wl_resource_from_link@plt>:
    c830:      	add	r12, pc, #0, #12
    c834:      	add	r12, r12, #126976
    c838:      	ldr	pc, [r12, #0x32c]!

0000c83c <wl_shm_buffer_get_height@plt>:
    c83c:      	add	r12, pc, #0, #12
    c840:      	add	r12, r12, #126976
    c844:      	ldr	pc, [r12, #0x324]!

0000c848 <wl_log_set_handler_server@plt>:
    c848:      	add	r12, pc, #0, #12
    c84c:      	add	r12, r12, #126976
    c850:      	ldr	pc, [r12, #0x31c]!

0000c854 <strtol@plt>:
    c854:      	add	r12, pc, #0, #12
    c858:      	add	r12, r12, #126976
    c85c:      	ldr	pc, [r12, #0x314]!

0000c860 <strcpy@plt>:
    c860:      	add	r12, pc, #0, #12
    c864:      	add	r12, r12, #126976
    c868:      	ldr	pc, [r12, #0x30c]!

0000c86c <wl_list_insert@plt>:
    c86c:      	add	r12, pc, #0, #12
    c870:      	add	r12, r12, #126976
    c874:      	ldr	pc, [r12, #0x304]!

0000c878 <printf@plt>:
    c878:      	add	r12, pc, #0, #12
    c87c:      	add	r12, r12, #126976
    c880:      	ldr	pc, [r12, #0x2fc]!

0000c884 <wl_global_destroy@plt>:
    c884:      	add	r12, pc, #0, #12
    c888:      	add	r12, r12, #126976
    c88c:      	ldr	pc, [r12, #0x2f4]!

0000c890 <raise@plt>:
    c890:      	add	r12, pc, #0, #12
    c894:      	add	r12, r12, #126976
    c898:      	ldr	pc, [r12, #0x2ec]!

0000c89c <wl_global_create@plt>:
    c89c:      	add	r12, pc, #0, #12
    c8a0:      	add	r12, r12, #126976
    c8a4:      	ldr	pc, [r12, #0x2e4]!

0000c8a8 <close@plt>:
    c8a8:      	add	r12, pc, #0, #12
    c8ac:      	add	r12, r12, #126976
    c8b0:      	ldr	pc, [r12, #0x2dc]!

0000c8b4 <png_read_end@plt>:
    c8b4:      	add	r12, pc, #0, #12
    c8b8:      	add	r12, r12, #126976
    c8bc:      	ldr	pc, [r12, #0x2d4]!

0000c8c0 <wl_event_source_timer_update@plt>:
    c8c0:      	add	r12, pc, #0, #12
    c8c4:      	add	r12, r12, #126976
    c8c8:      	ldr	pc, [r12, #0x2cc]!

0000c8cc <__ctype_b_loc@plt>:
    c8cc:      	add	r12, pc, #0, #12
    c8d0:      	add	r12, r12, #126976
    c8d4:      	ldr	pc, [r12, #0x2c4]!

0000c8d8 <wl_resource_get_version@plt>:
    c8d8:      	add	r12, pc, #0, #12
    c8dc:      	add	r12, r12, #126976
    c8e0:      	ldr	pc, [r12, #0x2bc]!

0000c8e4 <fprintf@plt>:
    c8e4:      	add	r12, pc, #0, #12
    c8e8:      	add	r12, r12, #126976
    c8ec:      	ldr	pc, [r12, #0x2b4]!

0000c8f0 <png_set_filler@plt>:
    c8f0:      	add	r12, pc, #0, #12
    c8f4:      	add	r12, r12, #126976
    c8f8:      	ldr	pc, [r12, #0x2ac]!

0000c8fc <malloc@plt>:
    c8fc:      	add	r12, pc, #0, #12
    c900:      	add	r12, r12, #126976
    c904:      	ldr	pc, [r12, #0x2a4]!

0000c908 <png_create_read_struct@plt>:
    c908:      	add	r12, pc, #0, #12
    c90c:      	add	r12, r12, #126976
    c910:      	ldr	pc, [r12, #0x29c]!

0000c914 <__getdelim@plt>:
    c914:      	add	r12, pc, #0, #12
    c918:      	add	r12, r12, #126976
    c91c:      	ldr	pc, [r12, #0x294]!

0000c920 <wl_display_terminate@plt>:
    c920:      	add	r12, pc, #0, #12
    c924:      	add	r12, r12, #126976
    c928:      	ldr	pc, [r12, #0x28c]!

0000c92c <wl_list_empty@plt>:
    c92c:      	add	r12, pc, #0, #12
    c930:      	add	r12, r12, #126976
    c934:      	ldr	pc, [r12, #0x284]!

0000c938 <dlerror@plt>:
    c938:      	add	r12, pc, #0, #12
    c93c:      	add	r12, r12, #126976
    c940:      	ldr	pc, [r12, #0x27c]!

0000c944 <fputc@plt>:
    c944:      	add	r12, pc, #0, #12
    c948:      	add	r12, r12, #126976
    c94c:      	ldr	pc, [r12, #0x274]!

0000c950 <getgrgid@plt>:
    c950:      	add	r12, pc, #0, #12
    c954:      	add	r12, r12, #126976
    c958:      	ldr	pc, [r12, #0x26c]!

0000c95c <png_read_update_info@plt>:
    c95c:      	add	r12, pc, #0, #12
    c960:      	add	r12, r12, #126976
    c964:      	ldr	pc, [r12, #0x264]!

0000c968 <wl_array_init@plt>:
    c968:      	add	r12, pc, #0, #12
    c96c:      	add	r12, r12, #126976
    c970:      	ldr	pc, [r12, #0x25c]!

0000c974 <memmove@plt>:
    c974:      	add	r12, pc, #0, #12
    c978:      	add	r12, r12, #126976
    c97c:      	ldr	pc, [r12, #0x254]!

0000c980 <fnmatch@plt>:
    c980:      	add	r12, pc, #0, #12
    c984:      	add	r12, r12, #126976
    c988:      	ldr	pc, [r12, #0x24c]!

0000c98c <wl_display_destroy@plt>:
    c98c:      	add	r12, pc, #0, #12
    c990:      	add	r12, r12, #126976
    c994:      	ldr	pc, [r12, #0x244]!

0000c998 <wl_display_init_shm@plt>:
    c998:      	add	r12, pc, #0, #12
    c99c:      	add	r12, r12, #126976
    c9a0:      	ldr	pc, [r12, #0x23c]!

0000c9a4 <wl_resource_post_no_memory@plt>:
    c9a4:      	add	r12, pc, #0, #12
    c9a8:      	add	r12, r12, #126976
    c9ac:      	ldr	pc, [r12, #0x234]!

0000c9b0 <wl_client_get_credentials@plt>:
    c9b0:      	add	r12, pc, #0, #12
    c9b4:      	add	r12, r12, #126976
    c9b8:      	ldr	pc, [r12, #0x22c]!

0000c9bc <puts@plt>:
    c9bc:      	add	r12, pc, #0, #12
    c9c0:      	add	r12, r12, #126976
    c9c4:      	ldr	pc, [r12, #0x224]!

0000c9c8 <wl_resource_get_id@plt>:
    c9c8:      	add	r12, pc, #0, #12
    c9cc:      	add	r12, r12, #126976
    c9d0:      	ldr	pc, [r12, #0x21c]!

0000c9d4 <wl_resource_get_link@plt>:
    c9d4:      	add	r12, pc, #0, #12
    c9d8:      	add	r12, r12, #126976
    c9dc:      	ldr	pc, [r12, #0x214]!

0000c9e0 <wl_event_loop_add_signal@plt>:
    c9e0:      	add	r12, pc, #0, #12
    c9e4:      	add	r12, r12, #126976
    c9e8:      	ldr	pc, [r12, #0x20c]!

0000c9ec <wl_client_get_destroy_listener@plt>:
    c9ec:      	add	r12, pc, #0, #12
    c9f0:      	add	r12, r12, #126976
    c9f4:      	ldr	pc, [r12, #0x204]!

0000c9f8 <wl_event_source_remove@plt>:
    c9f8:      	add	r12, pc, #0, #12
    c9fc:      	add	r12, r12, #126976
    ca00:      	ldr	pc, [r12, #0x1fc]!

0000ca04 <png_set_strip_16@plt>:
    ca04:      	add	r12, pc, #0, #12
    ca08:      	add	r12, r12, #126976
    ca0c:      	ldr	pc, [r12, #0x1f4]!

0000ca10 <__fxstat@plt>:
    ca10:      	add	r12, pc, #0, #12
    ca14:      	add	r12, r12, #126976
    ca18:      	ldr	pc, [r12, #0x1ec]!

0000ca1c <wl_client_get_display@plt>:
    ca1c:      	add	r12, pc, #0, #12
    ca20:      	add	r12, r12, #126976
    ca24:      	ldr	pc, [r12, #0x1e4]!

0000ca28 <strspn@plt>:
    ca28:      	add	r12, pc, #0, #12
    ca2c:      	add	r12, r12, #126976
    ca30:      	ldr	pc, [r12, #0x1dc]!

0000ca34 <mtdev_get@plt>:
    ca34:      	add	r12, pc, #0, #12
    ca38:      	add	r12, r12, #126976
    ca3c:      	ldr	pc, [r12, #0x1d4]!

0000ca40 <wl_resource_post_event@plt>:
    ca40:      	add	r12, pc, #0, #12
    ca44:      	add	r12, r12, #126976
    ca48:      	ldr	pc, [r12, #0x1cc]!

0000ca4c <png_set_bgr@plt>:
    ca4c:      	add	r12, pc, #0, #12
    ca50:      	add	r12, r12, #126976
    ca54:      	ldr	pc, [r12, #0x1c4]!

0000ca58 <png_destroy_read_struct@plt>:
    ca58:      	add	r12, pc, #0, #12
    ca5c:      	add	r12, r12, #126976
    ca60:      	ldr	pc, [r12, #0x1bc]!

0000ca64 <vfprintf@plt>:
    ca64:      	add	r12, pc, #0, #12
    ca68:      	add	r12, r12, #126976
    ca6c:      	ldr	pc, [r12, #0x1b4]!

0000ca70 <snprintf@plt>:
    ca70:      	add	r12, pc, #0, #12
    ca74:      	add	r12, r12, #126976
    ca78:      	ldr	pc, [r12, #0x1ac]!

0000ca7c <strcspn@plt>:
    ca7c:      	add	r12, pc, #0, #12
    ca80:      	add	r12, r12, #126976
    ca84:      	ldr	pc, [r12, #0x1a4]!

0000ca88 <strncmp@plt>:
    ca88:      	add	r12, pc, #0, #12
    ca8c:      	add	r12, r12, #126976
    ca90:      	ldr	pc, [r12, #0x19c]!

0000ca94 <wl_resource_set_user_data@plt>:
    ca94:      	add	r12, pc, #0, #12
    ca98:      	add	r12, r12, #126976
    ca9c:      	ldr	pc, [r12, #0x194]!

0000caa0 <realloc@plt>:
    caa0:      	add	r12, pc, #0, #12
    caa4:      	add	r12, r12, #126976
    caa8:      	ldr	pc, [r12, #0x18c]!

0000caac <wl_display_flush_clients@plt>:
    caac:      	add	r12, pc, #0, #12
    cab0:      	add	r12, r12, #126976
    cab4:      	ldr	pc, [r12, #0x184]!

0000cab8 <mtdev_get_abs_minimum@plt>:
    cab8:      	add	r12, pc, #0, #12
    cabc:      	add	r12, r12, #126976
    cac0:      	ldr	pc, [r12, #0x17c]!

0000cac4 <wl_display_add_socket@plt>:
    cac4:      	add	r12, pc, #0, #12
    cac8:      	add	r12, r12, #126976
    cacc:      	ldr	pc, [r12, #0x174]!

0000cad0 <__strdup@plt>:
    cad0:      	add	r12, pc, #0, #12
    cad4:      	add	r12, r12, #126976
    cad8:      	ldr	pc, [r12, #0x16c]!

0000cadc <wl_shm_buffer_get_format@plt>:
    cadc:      	add	r12, pc, #0, #12
    cae0:      	add	r12, r12, #126976
    cae4:      	ldr	pc, [r12, #0x164]!

0000cae8 <setenv@plt>:
    cae8:      	add	r12, pc, #0, #12
    caec:      	add	r12, r12, #126976
    caf0:      	ldr	pc, [r12, #0x15c]!

0000caf4 <strcmp@plt>:
    caf4:      	add	r12, pc, #0, #12
    caf8:      	add	r12, r12, #126976
    cafc:      	ldr	pc, [r12, #0x154]!

0000cb00 <exit@plt>:
    cb00:      	add	r12, pc, #0, #12
    cb04:      	add	r12, r12, #126976
    cb08:      	ldr	pc, [r12, #0x14c]!

0000cb0c <dlsym@plt>:
    cb0c:      	add	r12, pc, #0, #12
    cb10:      	add	r12, r12, #126976
    cb14:      	ldr	pc, [r12, #0x144]!

0000cb18 <wl_shm_buffer_get_stride@plt>:
    cb18:      	add	r12, pc, #0, #12
    cb1c:      	add	r12, r12, #126976
    cb20:      	ldr	pc, [r12, #0x13c]!

0000cb24 <wl_event_loop_add_idle@plt>:
    cb24:      	add	r12, pc, #0, #12
    cb28:      	add	r12, r12, #126976
    cb2c:      	ldr	pc, [r12, #0x134]!
    cb30:      	add	r12, pc, #0, #12
    cb34:      	add	r12, r12, #126976
    cb38:      	ldr	pc, [r12, #0x12c]!

Disassembly of section .text:

0000cb40 <.text>:
    cb40:      	push	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
    cb44:      	mov	r9, r0
    cb48:      	ldr	r0, [pc, #0x37c]        @ 0xcecc <.text+0x38c>
    cb4c:      	sub	sp, sp, #236
    cb50:      	mov	r8, r1
    cb54:      	ldr	r4, [pc, #0x374]        @ 0xced0 <.text+0x390>
    cb58:      	add	r0, pc, r0
    cb5c:      	bl	0xc5f0 <getenv@plt>     @ imm = #-0x574
    cb60:      	add	r5, pc, r4
    cb64:      	mov	r6, r0
    cb68:      	bl	0x1ebfc <wrealloc_real+0x48> @ imm = #0x1208c
    cb6c:      	bl	0x1944c <wlxs_shell_install_plugin+0x1a0> @ imm = #0xc8d8
    cb70:      	bl	0x1e7d4 <wlxs_log_install> @ imm = #0x11c5c
    cb74:      	ldr	r2, [pc, #0x358]        @ 0xced4 <.text+0x394>
    cb78:      	mov	r3, r5
    cb7c:      	ldr	r0, [r5, r2]
    cb80:      	bl	0xc848 <wl_log_set_handler_server@plt> @ imm = #-0x340
    cb84:      	bl	0xc644 <wl_display_create@plt> @ imm = #-0x548
    cb88:      	cmp	r6, #0
    cb8c:      	mov	r5, r0
    cb90:      	beq	0xce4c <.text+0x30c>    @ imm = #0x2b4
    cb94:      	ldrb	r3, [r6]
    cb98:      	cmp	r3, #48
    cb9c:      	beq	0xcbfc <.text+0xbc>     @ imm = #0x58
    cba0:      	ldr	r7, [pc, #0x330]        @ 0xced8 <.text+0x398>
    cba4:      	mov	r0, r6
    cba8:      	add	r1, pc, r7
    cbac:      	bl	0xc668 <fopen@plt>      @ imm = #-0x54c
    cbb0:      	subs	r7, r0, #0
    cbb4:      	beq	0xcdd4 <.text+0x294>    @ imm = #0x218
    cbb8:      	mov	r1, r9
    cbbc:      	mov	r2, r8
    cbc0:      	mov	r0, r7
    cbc4:      	bl	0xd498 <_start+0x57c>   @ imm = #0x8cc
    cbc8:      	cmp	r7, #0
    cbcc:      	mov	r4, r0
    cbd0:      	beq	0xcbe4 <.text+0xa4>     @ imm = #0xc
    cbd4:      	mov	r0, r7
    cbd8:      	bl	0xc5e4 <fclose@plt>     @ imm = #-0x5fc
    cbdc:      	cmp	r0, #0
    cbe0:      	bne	0xcd90 <.text+0x250>    @ imm = #0x1a8
    cbe4:      	cmp	r4, #0
    cbe8:      	cmpne	r5, #0
    cbec:      	moveq	r0, #1
    cbf0:      	bne	0xcc20 <.text+0xe0>     @ imm = #0x28
    cbf4:      	add	sp, sp, #236
    cbf8:      	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}
    cbfc:      	ldrb	r1, [r6, #0x1]
    cc00:      	cmp	r1, #0
    cc04:      	bne	0xcba0 <.text+0x60>     @ imm = #-0x6c
    cc08:      	mov	r1, r9
    cc0c:      	mov	r2, r8
    cc10:      	mov	r0, #0
    cc14:      	bl	0xd498 <_start+0x57c>   @ imm = #0x87c
    cc18:      	mov	r4, r0
    cc1c:      	b	0xcbe4 <.text+0xa4>     @ imm = #-0x40
    cc20:      	add	r6, sp, #36
    cc24:      	mov	r9, #0
    cc28:      	mov	r1, r9
    cc2c:      	mov	r2, #196
    cc30:      	mov	r0, r6
    cc34:      	str	r9, [sp, #0xc]
    cc38:      	str	r9, [sp, #0x10]
    cc3c:      	bl	0xc680 <memset@plt>     @ imm = #-0x5c4
    cc40:      	ldr	r3, [pc, #0x294]        @ 0xcedc <.text+0x39c>
    cc44:      	add	r2, sp, #232
    cc48:      	mov	r8, #1
    cc4c:      	mov	r0, r4
    cc50:      	add	r1, pc, r3
    cc54:      	str	r8, [r2, #-0xd4]!
    cc58:      	bl	0x11528 <wlxs_config_get_int> @ imm = #0x48c8
    cc5c:      	ldr	r0, [sp, #0x14]
    cc60:      	bl	0x1945c <wlxs_shell_install_plugin+0x1b0> @ imm = #0xc7f4
    cc64:      	ldr	r2, [pc, #0x274]        @ 0xcee0 <.text+0x3a0>
    cc68:      	mov	r0, r4
    cc6c:      	ldr	r10, [pc, #0x270]       @ 0xcee4 <.text+0x3a4>
    cc70:      	add	r1, pc, r2
    cc74:      	bl	0x116f0 <wlxs_config_get_flag> @ imm = #0x4a74
    cc78:      	add	r11, pc, r10
    cc7c:      	mov	r9, r0
    cc80:      	mov	r0, r11
    cc84:      	bl	0xc5f0 <getenv@plt>     @ imm = #-0x69c
    cc88:      	subs	r1, r0, #0
    cc8c:      	beq	0xce7c <.text+0x33c>    @ imm = #0x1e8
    cc90:      	ldr	r0, [pc, #0x250]        @ 0xcee8 <.text+0x3a8>
    cc94:      	add	r2, sp, #12
    cc98:      	ldr	r8, [pc, #0x24c]        @ 0xceec <.text+0x3ac>
    cc9c:      	add	r10, pc, r0
    cca0:      	mov	r0, r4
    cca4:      	add	r1, pc, r8
    cca8:      	bl	0x1145c <wlxs_config_get_string> @ imm = #0x47ac
    ccac:      	mov	r0, r5
    ccb0:      	bl	0xc71c <wl_display_get_event_loop@plt> @ imm = #-0x59c
    ccb4:      	mov	r2, r10
    ccb8:      	mov	r1, #15
    ccbc:      	mov	r3, r5
    ccc0:      	mov	r7, r0
    ccc4:      	bl	0xc9e0 <wl_event_loop_add_signal@plt> @ imm = #-0x2ec
    ccc8:      	mov	r2, r10
    cccc:      	mov	r1, #2
    ccd0:      	mov	r3, r5
    ccd4:      	mov	r11, r0
    ccd8:      	mov	r0, r7
    ccdc:      	bl	0xc9e0 <wl_event_loop_add_signal@plt> @ imm = #-0x304
    cce0:      	cmp	r9, #0
    cce4:      	str	r0, [sp, #0x4]
    cce8:      	beq	0xcda8 <.text+0x268>    @ imm = #0xb8
    ccec:      	mov	r0, r6
    ccf0:      	mov	r1, r5
    ccf4:      	mov	r2, r4
    ccf8:      	add	r7, sp, #16
    ccfc:      	bl	0xfd30 <wlxs_compositor_get_views_table+0x778> @ imm = #0x302c
    cd00:      	ldr	r3, [pc, #0x1e8]        @ 0xcef0 <.text+0x3b0>
    cd04:      	mov	r2, r7
    cd08:      	mov	r0, r4
    cd0c:      	add	r1, pc, r3
    cd10:      	bl	0x1145c <wlxs_config_get_string> @ imm = #0x4744
    cd14:      	cmp	r0, #0
    cd18:      	beq	0xce38 <.text+0x2f8>    @ imm = #0x118
    cd1c:      	ldr	r2, [pc, #0x1d0]        @ 0xcef4 <.text+0x3b4>
    cd20:      	add	r8, sp, #24
    cd24:      	mov	r10, #49
    cd28:      	add	r1, pc, r2
    cd2c:      	mov	r12, r8
    cd30:      	ldm	r1, {r0, r1, r2}
    cd34:      	stm	r12!, {r0, r1}
    cd38:      	strb	r2, [r12]
    cd3c:      	mov	r0, r4
    cd40:      	mov	r1, r8
    cd44:      	mov	r2, r7
    cd48:      	bl	0x1145c <wlxs_config_get_string> @ imm = #0x470c
    cd4c:      	cmp	r0, #0
    cd50:      	bne	0xcd78 <.text+0x238>    @ imm = #0x20
    cd54:      	mov	r0, r6
    cd58:      	ldr	r1, [sp, #0x10]
    cd5c:      	mov	r2, r4
    cd60:      	bl	0xfecc <wlxs_compositor_get_views_table+0x914> @ imm = #0x3164
    cd64:      	add	r0, r10, #1
    cd68:      	strb	r10, [sp, #0x1f]
    cd6c:      	uxtb	r10, r0
    cd70:      	cmp	r10, #59
    cd74:      	bne	0xcd3c <.text+0x1fc>    @ imm = #-0x40
    cd78:      	mov	r0, r4
    cd7c:      	bl	0x11924 <wlxs_config_has_any+0x18c> @ imm = #0x4ba0
    cd80:      	cmp	r9, #0
    cd84:      	beq	0xcde8 <.text+0x2a8>    @ imm = #0x5c
    cd88:      	mov	r0, #0
    cd8c:      	b	0xcbf4 <.text+0xb4>     @ imm = #-0x1a0
    cd90:      	ldr	lr, [pc, #0x160]        @ 0xcef8 <.text+0x3b8>
    cd94:      	mov	r2, r6
    cd98:      	mov	r0, #0
    cd9c:      	add	r1, pc, lr
    cda0:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0x11af8
    cda4:      	b	0xcbe4 <.text+0xa4>     @ imm = #-0x1c8
    cda8:      	mov	r0, r5
    cdac:      	ldr	r1, [sp, #0xc]
    cdb0:      	bl	0xcac4 <wl_display_add_socket@plt> @ imm = #-0x2f4
    cdb4:      	cmp	r0, #0
    cdb8:      	beq	0xccec <.text+0x1ac>    @ imm = #-0xd4
    cdbc:      	ldr	lr, [pc, #0x138]        @ 0xcefc <.text+0x3bc>
    cdc0:      	mov	r0, r9
    cdc4:      	add	r1, pc, lr
    cdc8:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0x11ad0
    cdcc:      	mov	r0, #1
    cdd0:      	bl	0xcb00 <exit@plt>       @ imm = #-0x2d8
    cdd4:      	ldr	r10, [pc, #0x124]       @ 0xcf00 <.text+0x3c0>
    cdd8:      	mov	r2, r6
    cddc:      	add	r1, pc, r10
    cde0:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0x11ab8
    cde4:      	b	0xcc08 <.text+0xc8>     @ imm = #-0x1e4
    cde8:      	add	r0, r6, #16
    cdec:      	bl	0xc92c <wl_list_empty@plt> @ imm = #-0x4c8
    cdf0:      	cmp	r0, #0
    cdf4:      	bne	0xce68 <.text+0x328>    @ imm = #0x6c
    cdf8:      	mov	r0, r5
    cdfc:      	bl	0xc6a4 <wl_display_run@plt> @ imm = #-0x760
    ce00:      	mov	r0, r11
    ce04:      	bl	0xc9f8 <wl_event_source_remove@plt> @ imm = #-0x414
    ce08:      	ldr	r0, [sp, #0x4]
    ce0c:      	bl	0xc9f8 <wl_event_source_remove@plt> @ imm = #-0x41c
    ce10:      	mov	r0, r6
    ce14:      	bl	0xef28 <wlxs_compositor_is_ignored_device+0x1ac> @ imm = #0x210c
    ce18:      	mov	r0, r5
    ce1c:      	bl	0xc98c <wl_display_destroy@plt> @ imm = #-0x498
    ce20:      	ldr	r3, [pc, #0xdc]         @ 0xcf04 <.text+0x3c4>
    ce24:      	mov	r0, #2
    ce28:      	add	r1, pc, r3
    ce2c:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0x11a6c
    ce30:      	bl	0x1e854 <wlxs_log_cleanup> @ imm = #0x11a1c
    ce34:      	b	0xcd88 <.text+0x248>    @ imm = #-0xb4
    ce38:      	mov	r0, r6
    ce3c:      	ldr	r1, [sp, #0x10]
    ce40:      	mov	r2, r4
    ce44:      	bl	0xfecc <wlxs_compositor_get_views_table+0x914> @ imm = #0x3080
    ce48:      	b	0xcd78 <.text+0x238>    @ imm = #-0xd8
    ce4c:      	ldr	r12, [pc, #0xb4]        @ 0xcf08 <.text+0x3c8>
    ce50:      	ldr	r11, [pc, #0xb4]        @ 0xcf0c <.text+0x3cc>
    ce54:      	add	r1, pc, r12
    ce58:      	add	r0, pc, r11
    ce5c:      	bl	0xc668 <fopen@plt>      @ imm = #-0x7fc
    ce60:      	mov	r7, r0
    ce64:      	b	0xcbb8 <.text+0x78>     @ imm = #-0x2b4
    ce68:      	ldr	r4, [pc, #0xa0]         @ 0xcf10 <.text+0x3d0>
    ce6c:      	mov	r0, r9
    ce70:      	add	r1, pc, r4
    ce74:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0x11a24
    ce78:      	b	0xcdf8 <.text+0x2b8>    @ imm = #-0x88
    ce7c:      	add	r2, sp, #232
    ce80:      	ldr	r12, [pc, #0x8c]        @ 0xcf14 <.text+0x3d4>
    ce84:      	mov	r0, r4
    ce88:      	str	r1, [r2, #-0xd0]!
    ce8c:      	add	r1, pc, r12
    ce90:      	bl	0x1145c <wlxs_config_get_string> @ imm = #0x45c4
    ce94:      	subs	r7, r0, #0
    ce98:      	bne	0xcc90 <.text+0x150>    @ imm = #-0x210
    ce9c:      	mov	r0, r11
    cea0:      	ldr	r1, [sp, #0x18]
    cea4:      	mov	r2, r7
    cea8:      	bl	0xcae8 <setenv@plt>     @ imm = #-0x3c8
    ceac:      	cmp	r0, #0
    ceb0:      	beq	0xcc90 <.text+0x150>    @ imm = #-0x228
    ceb4:      	ldr	lr, [pc, #0x5c]         @ 0xcf18 <.text+0x3d8>
    ceb8:      	mov	r0, r7
    cebc:      	ldr	r2, [sp, #0x18]
    cec0:      	add	r1, pc, lr
    cec4:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0x119d4
    cec8:      	b	0xcc90 <.text+0x150>    @ imm = #-0x240
    cecc:      	ldrdeq	r5, r6, [r1], -r0
    ced0:      	andeq	lr, r1, r4, asr #29
    ced4:      	andeq	r0, r0, r4, ror #4
    ced8:      	andeq	r4, r1, r8, lsl #15
    cedc:      	andeq	r2, r1, r8, ror #8
    cee0:      	andeq	r2, r1, r4, asr r6
    cee4:      	andeq	r5, r1, r12, lsl #28
    cee8:      	strheq	r2, [r1], -r4
    ceec:      	andeq	r2, r1, r0, lsr #13
    cef0:      	andeq	r2, r1, r0, lsr #8
    cef4:      	strdeq	r2, r3, [r1], -r8
    cef8:      	andeq	r5, r1, r4, asr #25
    cefc:      	andeq	r5, r1, r4, lsl #26
    cf00:      	andeq	r5, r1, r0, lsr #25
    cf04:      	ldrdeq	r5, r6, [r1], -r4
    cf08:      	ldrdeq	r4, r5, [r1], -r12
    cf0c:      	andeq	r5, r1, r8, ror #23
    cf10:      	andeq	r5, r1, r4, ror r12
    cf14:      	andeq	r5, r1, r8, lsl #24
    cf18:      	andeq	r5, r1, r0, ror #23

0000cf1c <_start>:
    cf1c:      	mov	r11, #0
    cf20:      	mov	lr, #0
    cf24:      	ldr	r1, [sp], #4
    cf28:      	mov	r2, sp
    cf2c:      	str	r2, [sp, #-0x4]!
    cf30:      	str	r0, [sp, #-0x4]!
    cf34:      	ldr	r12, [pc, #0x10]        @ 0xcf4c <_start+0x30>
    cf38:      	str	r12, [sp, #-0x4]!
    cf3c:      	ldr	r0, [pc, #0xc]          @ 0xcf50 <_start+0x34>
    cf40:      	ldr	r3, [pc, #0xc]          @ 0xcf54 <_start+0x38>
    cf44:      	bl	0xc554 <__libc_start_main@plt> @ imm = #-0x9f8
    cf48:      	bl	0xc500 <abort@plt>      @ imm = #-0xa50
    cf4c:      	andeq	pc, r1, r4
    cf50:      	andeq	r12, r0, r0, asr #22
    cf54:      	andeq	lr, r1, r0, lsr #31
    cf58:      	ldr	r3, [pc, #0x14]         @ 0xcf74 <_start+0x58>
    cf5c:      	ldr	r2, [pc, #0x14]         @ 0xcf78 <_start+0x5c>
    cf60:      	add	r3, pc, r3
    cf64:      	ldr	r2, [r3, r2]
    cf68:      	cmp	r2, #0
    cf6c:      	bxeq	lr
    cf70:      	b	0xc584 <__gmon_start__@plt> @ imm = #-0x9f4
    cf74:      	andeq	lr, r1, r4, asr #21
    cf78:      	andeq	r0, r0, r4, asr #4
    cf7c:      	push	{r3, lr}
    cf80:      	movw	r0, #0xbe40
    cf84:      	ldr	r3, [pc, #0x24]         @ 0xcfb0 <_start+0x94>
    cf88:      	movt	r0, #0x2
    cf8c:      	rsb	r3, r0, r3
    cf90:      	cmp	r3, #6
    cf94:      	popls	{r3, pc}
    cf98:      	movw	r3, #0x0
    cf9c:      	movt	r3, #0x0
    cfa0:      	cmp	r3, #0
    cfa4:      	popeq	{r3, pc}
    cfa8:      	blx	r3
    cfac:      	pop	{r3, pc}
    cfb0:      	andeq	r11, r2, r3, asr #28
    cfb4:      	push	{r3, lr}
    cfb8:      	movw	r0, #0xbe40
    cfbc:      	movw	r3, #0xbe40
    cfc0:      	movt	r0, #0x2
    cfc4:      	movt	r3, #0x2
    cfc8:      	rsb	r3, r0, r3
    cfcc:      	asr	r3, r3, #2
    cfd0:      	add	r3, r3, r3, lsr #31
    cfd4:      	asrs	r1, r3, #1
    cfd8:      	popeq	{r3, pc}
    cfdc:      	movw	r2, #0x0
    cfe0:      	movt	r2, #0x0
    cfe4:      	cmp	r2, #0
    cfe8:      	popeq	{r3, pc}
    cfec:      	blx	r2
    cff0:      	pop	{r3, pc}
    cff4:      	push	{r4, lr}
    cff8:      	movw	r4, #0xbe40
    cffc:      	movt	r4, #0x2
    d000:      	ldrb	r3, [r4]
    d004:      	cmp	r3, #0
    d008:      	popne	{r4, pc}
    d00c:      	bl	0xcf7c <_start+0x60>    @ imm = #-0x98
    d010:      	mov	r3, #1
    d014:      	strb	r3, [r4]
    d018:      	pop	{r4, pc}
    d01c:      	movw	r0, #0xb890
    d020:      	movt	r0, #0x2
    d024:      	push	{r3, lr}
    d028:      	ldr	r3, [r0]
    d02c:      	cmp	r3, #0
    d030:      	beq	0xd048 <_start+0x12c>   @ imm = #0x10
    d034:      	movw	r3, #0x0
    d038:      	movt	r3, #0x0
    d03c:      	cmp	r3, #0
    d040:      	beq	0xd048 <_start+0x12c>   @ imm = #0x0
    d044:      	blx	r3
    d048:      	pop	{r3, lr}
    d04c:      	b	0xcfb4 <_start+0x98>    @ imm = #-0xa0
    d050:      	push	{r4, r5, r6, r7, r8, lr}
    d054:      	subs	r6, r0, #0
    d058:      	popeq	{r4, r5, r6, r7, r8, pc}
    d05c:      	ldr	r0, [r6]
    d060:      	mov	r4, #0
    d064:      	bl	0xd050 <_start+0x134>   @ imm = #-0x1c
    d068:      	ldr	r7, [pc, #0x4c]         @ 0xd0bc <_start+0x1a0>
    d06c:      	movw	r8, #0xffb
    d070:      	add	r7, pc, r7
    d074:      	add	r3, r6, r4
    d078:      	add	r5, r6, r4
    d07c:      	add	r5, r5, #5
    d080:      	mov	r1, r7
    d084:      	ldrb	r0, [r3, #0x4]
    d088:      	mov	r2, r5
    d08c:      	tst	r0, #128
    d090:      	bne	0xd0b0 <_start+0x194>   @ imm = #0x18
    d094:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0x11804
    d098:      	mov	r0, r5
    d09c:      	bl	0xc7d0 <strlen@plt>     @ imm = #-0x8d4
    d0a0:      	add	r0, r0, #2
    d0a4:      	add	r4, r4, r0
    d0a8:      	cmp	r4, r8
    d0ac:      	bls	0xd074 <_start+0x158>   @ imm = #-0x40
    d0b0:      	mov	r0, r6
    d0b4:      	pop	{r4, r5, r6, r7, r8, lr}
    d0b8:      	b	0xc728 <free@plt>       @ imm = #-0x998
    d0bc:      	andeq	r2, r1, r4, asr #32
    d0c0:      	push	{r4, r5, r6, r7, r8, r9, lr}
    d0c4:      	subs	r4, r0, #0
    d0c8:      	sub	sp, sp, #12
    d0cc:      	mov	r9, r1
    d0d0:      	mov	r8, r2
    d0d4:      	mov	r6, r3
    d0d8:      	beq	0xd210 <_start+0x2f4>   @ imm = #0x130
    d0dc:      	ldr	r12, [r4, #0x8]
    d0e0:      	ldr	r7, [r4, #0xc]
    d0e4:      	cmp	r12, #0
    d0e8:      	add	r0, r7, #1
    d0ec:      	moveq	r7, r12
    d0f0:      	beq	0xd108 <_start+0x1ec>   @ imm = #0x10
    d0f4:      	movw	r3, #0xffb
    d0f8:      	cmp	r0, r3
    d0fc:      	rsbls	r7, r7, #4080
    d100:      	addls	r7, r7, #11
    d104:      	movhi	r7, #0
    d108:      	cmp	r12, #0
    d10c:      	str	r6, [sp, #0x4]
    d110:      	addne	r0, r12, r0
    d114:      	mov	r1, r7
    d118:      	moveq	r0, r12
    d11c:      	addne	r0, r0, #4
    d120:      	mov	r2, r8
    d124:      	ldr	r3, [sp, #0x4]
    d128:      	bl	0xc59c <vsnprintf@plt>  @ imm = #-0xb94
    d12c:      	ldr	r12, [r4, #0x8]
    d130:      	cmp	r12, #0
    d134:      	mov	r5, r0
    d138:      	beq	0xd144 <_start+0x228>   @ imm = #0x4
    d13c:      	cmp	r7, r0
    d140:      	bhi	0xd1c8 <_start+0x2ac>   @ imm = #0x80
    d144:      	ldr	r2, [pc, #0xdc]         @ 0xd228 <_start+0x30c>
    d148:      	mov	r1, #4096
    d14c:      	mov	r0, #1
    d150:      	mov	r3, #77
    d154:      	add	r2, pc, r2
    d158:      	bl	0x1eb6c <wcalloc_real>  @ imm = #0x11a0c
    d15c:      	ldr	r12, [r4, #0xc]
    d160:      	movw	r1, #0xffb
    d164:      	ldr	r7, [r4, #0x8]
    d168:      	cmp	r12, r1
    d16c:      	bhi	0xd184 <_start+0x268>   @ imm = #0x10
    d170:      	cmp	r7, #0
    d174:      	addne	r7, r7, r12
    d178:      	mvnne	r12, #0
    d17c:      	strbne	r12, [r7, #0x4]
    d180:      	ldrne	r7, [r4, #0x8]
    d184:      	movw	r3, #0xffa
    d188:      	cmp	r5, r3
    d18c:      	str	r7, [r0]
    d190:      	mov	r2, #0
    d194:      	str	r0, [r4, #0x8]
    d198:      	movls	r3, #1
    d19c:      	str	r2, [r4, #0xc]
    d1a0:      	bhi	0xd1ec <_start+0x2d0>   @ imm = #0x44
    d1a4:      	add	r0, r0, r3
    d1a8:      	rsb	r3, r2, #4080
    d1ac:      	add	r1, r3, #11
    d1b0:      	add	r0, r0, #4
    d1b4:      	mov	r2, r8
    d1b8:      	mov	r3, r6
    d1bc:      	str	r6, [sp, #0x4]
    d1c0:      	bl	0xc59c <vsnprintf@plt>  @ imm = #-0xc2c
    d1c4:      	ldr	r12, [r4, #0x8]
    d1c8:      	ldr	r8, [r4, #0xc]
    d1cc:      	add	r6, r12, r8
    d1d0:      	strb	r9, [r6, #0x4]
    d1d4:      	ldr	r9, [r4, #0xc]
    d1d8:      	add	r1, r9, #2
    d1dc:      	add	r5, r1, r5
    d1e0:      	str	r5, [r4, #0xc]
    d1e4:      	add	sp, sp, #12
    d1e8:      	pop	{r4, r5, r6, r7, r8, r9, pc}
    d1ec:      	ldr	lr, [pc, #0x38]         @ 0xd22c <_start+0x310>
    d1f0:      	mov	r0, r9
    d1f4:      	mov	r2, r5
    d1f8:      	add	r1, pc, lr
    d1fc:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0x1169c
    d200:      	ldr	r2, [r4, #0xc]
    d204:      	ldr	r0, [r4, #0x8]
    d208:      	add	r3, r2, #1
    d20c:      	b	0xd1a4 <_start+0x288>   @ imm = #-0x70
    d210:      	ldr	r4, [pc, #0x18]         @ 0xd230 <_start+0x314>
    d214:      	mov	r2, #62
    d218:      	ldr	r7, [pc, #0x14]         @ 0xd234 <_start+0x318>
    d21c:      	add	r0, pc, r4
    d220:      	add	r1, pc, r7
    d224:      	bl	0x1ea54 <npe_abort>     @ imm = #0x11828
    d228:      	andeq	r1, r1, r4, asr #29
    d22c:      	andeq	r1, r1, r4, lsr lr
    d230:      	strdeq	r1, r2, [r1], -r0
    d234:      	strdeq	r1, r2, [r1], -r8
    d238:      	push	{r4, lr}
    d23c:      	subs	r4, r0, #0
    d240:      	beq	0xd280 <_start+0x364>   @ imm = #0x38
    d244:      	ldr	r3, [r4, #0xc]
    d248:      	movw	r2, #0xffb
    d24c:      	ldr	r0, [r4, #0x8]
    d250:      	cmp	r3, r2
    d254:      	bhi	0xd26c <_start+0x350>   @ imm = #0x10
    d258:      	cmp	r0, #0
    d25c:      	addne	r0, r0, r3
    d260:      	mvnne	r3, #0
    d264:      	strbne	r3, [r0, #0x4]
    d268:      	ldrne	r0, [r4, #0x8]
    d26c:      	bl	0xd050 <_start+0x134>   @ imm = #-0x224
    d270:      	mov	r0, #0
    d274:      	str	r0, [r4, #0x8]
    d278:      	str	r0, [r4, #0xc]
    d27c:      	pop	{r4, pc}
    d280:      	ldr	r1, [pc, #0x10]         @ 0xd298 <_start+0x37c>
    d284:      	mov	r2, #124
    d288:      	ldr	r4, [pc, #0xc]          @ 0xd29c <_start+0x380>
    d28c:      	add	r0, pc, r1
    d290:      	add	r1, pc, r4
    d294:      	bl	0x1ea54 <npe_abort>     @ imm = #0x117b8
    d298:      	andeq	r1, r1, r0, lsl #27
    d29c:      	andeq	r1, r1, r8, lsl #27
    d2a0:      	ldr	r0, [pc, #0x4]          @ 0xd2ac <_start+0x390>
    d2a4:      	add	r0, pc, r0
    d2a8:      	bx	lr
    d2ac:      	andeq	lr, r1, r4, lsl r10
    d2b0:      	mov	r0, r1
    d2b4:      	b	0xc614 <wl_resource_destroy@plt> @ imm = #-0xca8
    d2b8:      	push	{r4, r5, r6, r7, r8, lr}
    d2bc:      	mov	r0, r1
    d2c0:      	mov	r7, r2
    d2c4:      	mov	r6, r3
    d2c8:      	ldr	r4, [sp, #0x18]
    d2cc:      	ldr	r5, [sp, #0x1c]
    d2d0:      	bl	0xc674 <wl_resource_get_user_data@plt> @ imm = #-0xc64
    d2d4:      	cmp	r0, #0
    d2d8:      	beq	0xd300 <_start+0x3e4>   @ imm = #0x20
    d2dc:      	cmp	r4, #0
    d2e0:      	cmpgt	r5, #0
    d2e4:      	pople	{r4, r5, r6, r7, r8, pc}
    d2e8:      	str	r5, [sp, #0x18]
    d2ec:      	mov	r1, r7
    d2f0:      	mov	r2, r6
    d2f4:      	mov	r3, r4
    d2f8:      	pop	{r4, r5, r6, r7, r8, lr}
    d2fc:      	b	0x18230 <wlxs_region_subtract> @ imm = #0xaf2c
    d300:      	ldr	r0, [pc, #0x18]         @ 0xd320 <_start+0x404>
    d304:      	mov	r2, #51
    d308:      	ldr	r1, [pc, #0x14]         @ 0xd324 <_start+0x408>
    d30c:      	ldr	r3, [pc, #0x14]         @ 0xd328 <_start+0x40c>
    d310:      	add	r0, pc, r0
    d314:      	add	r1, pc, r1
    d318:      	add	r3, pc, r3
    d31c:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xc5c
    d320:      	andeq	r1, r1, r0, ror sp
    d324:      	andeq	r1, r1, r4, ror sp
    d328:      	andeq	r1, r1, r12, lsr sp
    d32c:      	push	{r4, r5, r6, r7, r8, lr}
    d330:      	mov	r0, r1
    d334:      	mov	r7, r2
    d338:      	mov	r6, r3
    d33c:      	ldr	r4, [sp, #0x18]
    d340:      	ldr	r5, [sp, #0x1c]
    d344:      	bl	0xc674 <wl_resource_get_user_data@plt> @ imm = #-0xcd8
    d348:      	cmp	r0, #0
    d34c:      	beq	0xd374 <_start+0x458>   @ imm = #0x20
    d350:      	cmp	r4, #0
    d354:      	cmpgt	r5, #0
    d358:      	pople	{r4, r5, r6, r7, r8, pc}
    d35c:      	str	r5, [sp, #0x18]
    d360:      	mov	r1, r7
    d364:      	mov	r2, r6
    d368:      	mov	r3, r4
    d36c:      	pop	{r4, r5, r6, r7, r8, lr}
    d370:      	b	0x17e5c <wlxs_region_union> @ imm = #0xaae4
    d374:      	ldr	r3, [pc, #0x1c]         @ 0xd398 <_start+0x47c>
    d378:      	mov	r2, #41
    d37c:      	ldr	r0, [pc, #0x18]         @ 0xd39c <_start+0x480>
    d380:      	ldr	r4, [pc, #0x18]         @ 0xd3a0 <_start+0x484>
    d384:      	add	r1, pc, r3
    d388:      	add	r3, r1, #16
    d38c:      	add	r0, pc, r0
    d390:      	add	r1, pc, r4
    d394:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xcd4
    d398:      	ldrdeq	r1, r2, [r1], -r0
    d39c:      	strdeq	r1, r2, [r1], -r4
    d3a0:      	strdeq	r1, r2, [r1], -r8
    d3a4:      	push	{r4, lr}
    d3a8:      	bl	0xc674 <wl_resource_get_user_data@plt> @ imm = #-0xd3c
    d3ac:      	subs	r4, r0, #0
    d3b0:      	beq	0xd3c4 <_start+0x4a8>   @ imm = #0xc
    d3b4:      	bl	0x173c0 <wlxs_region_fini> @ imm = #0xa004
    d3b8:      	mov	r0, r4
    d3bc:      	pop	{r4, lr}
    d3c0:      	b	0xc728 <free@plt>       @ imm = #-0xca0
    d3c4:      	ldr	r3, [pc, #0x1c]         @ 0xd3e8 <_start+0x4cc>
    d3c8:      	mov	r2, #67
    d3cc:      	ldr	r0, [pc, #0x18]         @ 0xd3ec <_start+0x4d0>
    d3d0:      	ldr	r12, [pc, #0x18]        @ 0xd3f0 <_start+0x4d4>
    d3d4:      	add	r1, pc, r3
    d3d8:      	add	r3, r1, #28
    d3dc:      	add	r0, pc, r0
    d3e0:      	add	r1, pc, r12
    d3e4:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xd24
    d3e8:      	andeq	r1, r1, r0, lsl #25
    d3ec:      	andeq	r1, r1, r4, lsr #25
    d3f0:      	andeq	r1, r1, r8, lsr #25
    d3f4:      	ldr	r0, [pc, #0x4]          @ 0xd400 <_start+0x4e4>
    d3f8:      	add	r0, pc, r0
    d3fc:      	bx	lr
    d400:      	ldrdeq	lr, pc, [r1], -r0
    d404:      	push	{r4, r5, r6, lr}
    d408:      	mov	r5, r0
    d40c:      	mov	r6, r1
    d410:      	mov	r0, #1
    d414:      	mov	r1, #12
    d418:      	bl	0xc62c <calloc@plt>     @ imm = #-0xdf4
    d41c:      	ldr	r12, [pc, #0x64]        @ 0xd488 <_start+0x56c>
    d420:      	add	r12, pc, r12
    d424:      	subs	r4, r0, #0
    d428:      	beq	0xd474 <_start+0x558>   @ imm = #0x44
    d42c:      	ldr	r1, [pc, #0x58]         @ 0xd48c <_start+0x570>
    d430:      	mov	r0, r5
    d434:      	mov	r3, r6
    d438:      	mov	r2, #1
    d43c:      	ldr	r1, [r12, r1]
    d440:      	bl	0xc824 <wl_resource_create@plt> @ imm = #-0xc24
    d444:      	subs	r5, r0, #0
    d448:      	beq	0xd474 <_start+0x558>   @ imm = #0x24
    d44c:      	ldr	r2, [pc, #0x3c]         @ 0xd490 <_start+0x574>
    d450:      	ldr	r3, [pc, #0x3c]         @ 0xd494 <_start+0x578>
    d454:      	add	r1, pc, r2
    d458:      	mov	r2, r4
    d45c:      	add	r3, pc, r3
    d460:      	bl	0xc74c <wl_resource_set_implementation@plt> @ imm = #-0xd1c
    d464:      	mov	r0, r4
    d468:      	bl	0x1737c <wlxs_region_init> @ imm = #0x9f0c
    d46c:      	mov	r0, r5
    d470:      	pop	{r4, r5, r6, pc}
    d474:      	mov	r0, r4
    d478:      	mov	r5, #0
    d47c:      	bl	0xc728 <free@plt>       @ imm = #-0xd5c
    d480:      	mov	r0, r5
    d484:      	pop	{r4, r5, r6, pc}
    d488:      	andeq	lr, r1, r4, lsl #12
    d48c:      	andeq	r0, r0, r0, asr r2
    d490:      	andeq	lr, r1, r4, ror r8
    d494:      	<unknown>
    d498:      	push	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
    d49c:      	sub	sp, sp, #604
    d4a0:      	add	r3, sp, #340
    d4a4:      	mov	r10, r0
    d4a8:      	str	r3, [sp, #0x24]
    d4ac:      	str	r1, [sp, #0x14]
    d4b0:      	str	r2, [sp, #0x10]
    d4b4:      	bl	0x1186c <wlxs_config_has_any+0xd4> @ imm = #0x43b0
    d4b8:      	ldr	r1, [pc, #0x798]        @ 0xdc58 <_start+0xd3c>
    d4bc:      	mov	r2, #260
    d4c0:      	ldr	r4, [pc, #0x794]        @ 0xdc5c <_start+0xd40>
    d4c4:      	add	r1, pc, r1
    d4c8:      	add	r5, pc, r4
    d4cc:      	str	r5, [sp, #0x18]
    d4d0:      	mov	r9, r0
    d4d4:      	add	r0, sp, #340
    d4d8:      	bl	0xc7f4 <memcpy@plt>     @ imm = #-0xcec
    d4dc:      	ldr	r7, [sp, #0x154]
    d4e0:      	cmp	r7, #0
    d4e4:      	beq	0xdc2c <_start+0xd10>   @ imm = #0x740
    d4e8:      	mov	r4, #0
    d4ec:      	add	r6, sp, #360
    d4f0:      	add	r8, sp, #132
    d4f4:      	add	r0, sp, #340
    d4f8:      	mov	r5, r4
    d4fc:      	mov	r11, #58
    d500:      	ldm	r0, {r0, r1, r2, r3}
    d504:      	add	r12, r8, r5, lsl #4
    d508:      	add	lr, r4, #1
    d50c:      	cmp	r1, #1
    d510:      	stm	r12, {r0, r1, r2, r3}
    d514:      	add	r0, sp, #600
    d518:      	add	r2, r0, r4
    d51c:      	strb	r3, [r2, #-0x1fc]
    d520:      	beq	0xd53c <_start+0x620>   @ imm = #0x14
    d524:      	cmp	r1, #2
    d528:      	add	r3, r0, lr
    d52c:      	movne	r4, lr
    d530:      	bne	0xd54c <_start+0x630>   @ imm = #0x14
    d534:      	add	lr, r4, #2
    d538:      	strb	r11, [r3, #-0x1fc]
    d53c:      	add	r1, sp, #600
    d540:      	add	r4, lr, #1
    d544:      	add	r12, r1, lr
    d548:      	strb	r11, [r12, #-0x1fc]
    d54c:      	mov	r0, r6
    d550:      	ldr	r2, [r6], #20
    d554:      	add	r5, r5, #1
    d558:      	cmp	r2, #0
    d55c:      	bne	0xd500 <_start+0x5e4>   @ imm = #-0x64
    d560:      	add	r6, sp, #92
    d564:      	add	r2, r8, r5, lsl #4
    d568:      	add	r11, r6, r4
    d56c:      	str	r6, [sp, #0xc]
    d570:      	mov	r3, r2
    d574:      	mov	r4, #0
    d578:      	cmp	r10, #0
    d57c:      	str	r4, [r3], #4
    d580:      	add	lr, r3, #4
    d584:      	str	r4, [r2, #0x4]
    d588:      	strb	r4, [r11]
    d58c:      	str	r4, [lr], #4
    d590:      	str	r4, [lr]
    d594:      	beq	0xd5ac <_start+0x690>   @ imm = #0x10
    d598:      	mov	r1, r10
    d59c:      	mov	r0, r9
    d5a0:      	bl	0x11280 <wlxs_compositor_add_client+0x3f0> @ imm = #0x3cd8
    d5a4:      	cmp	r0, r4
    d5a8:      	bne	0xdac8 <_start+0xbac>   @ imm = #0x518
    d5ac:      	mov	r1, #0
    d5b0:      	ldr	r0, [pc, #0x6a8]        @ 0xdc60 <_start+0xd44>
    d5b4:      	str	r1, [sp, #0x1c]
    d5b8:      	str	r1, [sp, #0x20]
    d5bc:      	add	r2, pc, r0
    d5c0:      	ldr	r6, [pc, #0x69c]        @ 0xdc64 <_start+0xd48>
    d5c4:      	ldr	r4, [pc, #0x69c]        @ 0xdc68 <_start+0xd4c>
    d5c8:      	ldr	r10, [pc, #0x69c]       @ 0xdc6c <_start+0xd50>
    d5cc:      	add	r3, pc, r6
    d5d0:      	ldr	r12, [pc, #0x698]       @ 0xdc70 <_start+0xd54>
    d5d4:      	add	lr, pc, r4
    d5d8:      	ldr	r1, [pc, #0x694]        @ 0xdc74 <_start+0xd58>
    d5dc:      	add	r11, pc, r10
    d5e0:      	add	r5, pc, r12
    d5e4:      	str	r2, [sp, #0x34]
    d5e8:      	add	r0, pc, r1
    d5ec:      	str	r3, [sp, #0x38]
    d5f0:      	str	lr, [sp, #0x3c]
    d5f4:      	str	r11, [sp, #0x28]
    d5f8:      	str	r5, [sp, #0x2c]
    d5fc:      	str	r0, [sp, #0x30]
    d600:      	mov	r6, #0
    d604:      	ldr	r2, [sp, #0xc]
    d608:      	mov	r3, r8
    d60c:      	str	r6, [sp]
    d610:      	ldr	r0, [sp, #0x14]
    d614:      	ldr	r1, [sp, #0x10]
    d618:      	bl	0xc758 <getopt_long@plt> @ imm = #-0xec8
    d61c:      	cmp	r0, #0
    d620:      	sub	r2, r0, #63
    d624:      	ble	0xdaa0 <_start+0xb84>   @ imm = #0x474
    d628:      	cmp	r2, #57
    d62c:      	addls	pc, pc, r2, lsl #2
    d630:      	b	0xd604 <_start+0x6e8>   @ imm = #-0x34
    d634:      	b	0xd9d8 <_start+0xabc>   @ imm = #0x39c
    d638:      	b	0xd604 <_start+0x6e8>   @ imm = #-0x3c
    d63c:      	b	0xd604 <_start+0x6e8>   @ imm = #-0x40
    d640:      	b	0xd604 <_start+0x6e8>   @ imm = #-0x44
    d644:      	b	0xd604 <_start+0x6e8>   @ imm = #-0x48
    d648:      	b	0xd604 <_start+0x6e8>   @ imm = #-0x4c
    d64c:      	b	0xd604 <_start+0x6e8>   @ imm = #-0x50
    d650:      	b	0xd604 <_start+0x6e8>   @ imm = #-0x54
    d654:      	b	0xd604 <_start+0x6e8>   @ imm = #-0x58
    d658:      	b	0xd604 <_start+0x6e8>   @ imm = #-0x5c
    d65c:      	b	0xd604 <_start+0x6e8>   @ imm = #-0x60
    d660:      	b	0xd604 <_start+0x6e8>   @ imm = #-0x64
    d664:      	b	0xd604 <_start+0x6e8>   @ imm = #-0x68
    d668:      	b	0xd604 <_start+0x6e8>   @ imm = #-0x6c
    d66c:      	b	0xd604 <_start+0x6e8>   @ imm = #-0x70
    d670:      	b	0xd604 <_start+0x6e8>   @ imm = #-0x74
    d674:      	b	0xd604 <_start+0x6e8>   @ imm = #-0x78
    d678:      	b	0xd97c <_start+0xa60>   @ imm = #0x2fc
    d67c:      	b	0xd604 <_start+0x6e8>   @ imm = #-0x80
    d680:      	b	0xd604 <_start+0x6e8>   @ imm = #-0x84
    d684:      	b	0xd95c <_start+0xa40>   @ imm = #0x2d0
    d688:      	b	0xd604 <_start+0x6e8>   @ imm = #-0x8c
    d68c:      	b	0xd604 <_start+0x6e8>   @ imm = #-0x90
    d690:      	b	0xd948 <_start+0xa2c>   @ imm = #0x2b0
    d694:      	b	0xd604 <_start+0x6e8>   @ imm = #-0x98
    d698:      	b	0xd604 <_start+0x6e8>   @ imm = #-0x9c
    d69c:      	b	0xd604 <_start+0x6e8>   @ imm = #-0xa0
    d6a0:      	b	0xd604 <_start+0x6e8>   @ imm = #-0xa4
    d6a4:      	b	0xd604 <_start+0x6e8>   @ imm = #-0xa8
    d6a8:      	b	0xd604 <_start+0x6e8>   @ imm = #-0xac
    d6ac:      	b	0xd604 <_start+0x6e8>   @ imm = #-0xb0
    d6b0:      	b	0xd604 <_start+0x6e8>   @ imm = #-0xb4
    d6b4:      	b	0xd604 <_start+0x6e8>   @ imm = #-0xb8
    d6b8:      	b	0xd604 <_start+0x6e8>   @ imm = #-0xbc
    d6bc:      	b	0xd604 <_start+0x6e8>   @ imm = #-0xc0
    d6c0:      	b	0xd604 <_start+0x6e8>   @ imm = #-0xc4
    d6c4:      	b	0xd604 <_start+0x6e8>   @ imm = #-0xc8
    d6c8:      	b	0xd924 <_start+0xa08>   @ imm = #0x254
    d6cc:      	b	0xd604 <_start+0x6e8>   @ imm = #-0xd0
    d6d0:      	b	0xd604 <_start+0x6e8>   @ imm = #-0xd4
    d6d4:      	b	0xd604 <_start+0x6e8>   @ imm = #-0xd8
    d6d8:      	b	0xd908 <_start+0x9ec>   @ imm = #0x228
    d6dc:      	b	0xd8a0 <_start+0x984>   @ imm = #0x1bc
    d6e0:      	b	0xd604 <_start+0x6e8>   @ imm = #-0xe4
    d6e4:      	b	0xd604 <_start+0x6e8>   @ imm = #-0xe8
    d6e8:      	b	0xd858 <_start+0x93c>   @ imm = #0x168
    d6ec:      	b	0xd604 <_start+0x6e8>   @ imm = #-0xf0
    d6f0:      	b	0xd604 <_start+0x6e8>   @ imm = #-0xf4
    d6f4:      	b	0xd604 <_start+0x6e8>   @ imm = #-0xf8
    d6f8:      	b	0xd780 <_start+0x864>   @ imm = #0x80
    d6fc:      	b	0xd604 <_start+0x6e8>   @ imm = #-0x100
    d700:      	b	0xd604 <_start+0x6e8>   @ imm = #-0x104
    d704:      	b	0xd87c <_start+0x960>   @ imm = #0x170
    d708:      	b	0xd604 <_start+0x6e8>   @ imm = #-0x10c
    d70c:      	b	0xd604 <_start+0x6e8>   @ imm = #-0x110
    d710:      	b	0xd774 <_start+0x858>   @ imm = #0x5c
    d714:      	b	0xd604 <_start+0x6e8>   @ imm = #-0x118
    d718:      	b	0xd71c <_start+0x800>   @ imm = #-0x4
    d71c:      	ldr	r3, [pc, #0x554]        @ 0xdc78 <_start+0xd5c>
    d720:      	mov	r1, #61
    d724:      	ldr	r4, [sp, #0x18]
    d728:      	ldr	lr, [r4, r3]
    d72c:      	ldr	r11, [lr]
    d730:      	mov	r0, r11
    d734:      	bl	0xc608 <strchr@plt>     @ imm = #-0x1134
    d738:      	ldrb	r12, [r11]
    d73c:      	cmp	r12, #0
    d740:      	mov	r10, r0
    d744:      	beq	0xd764 <_start+0x848>   @ imm = #0x18
    d748:      	cmp	r0, #0
    d74c:      	beq	0xdc44 <_start+0xd28>   @ imm = #0x4f0
    d750:      	mov	r1, #0
    d754:      	strb	r1, [r0]
    d758:      	ldrb	r5, [r11]
    d75c:      	cmp	r5, r1
    d760:      	bne	0xdb14 <_start+0xbf8>   @ imm = #0x3ac
    d764:      	mov	r0, #0
    d768:      	ldr	r1, [sp, #0x34]
    d76c:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0x1112c
    d770:      	b	0xd600 <_start+0x6e4>   @ imm = #-0x178
    d774:      	ldr	r0, [sp, #0x2c]
    d778:      	bl	0xc9bc <puts@plt>       @ imm = #-0xdc4
    d77c:      	b	0xd600 <_start+0x6e4>   @ imm = #-0x184
    d780:      	ldr	r2, [sp, #0x18]
    d784:      	mov	r1, #44
    d788:      	ldr	r5, [pc, #0x4e8]        @ 0xdc78 <_start+0xd5c>
    d78c:      	ldr	r11, [r2, r5]
    d790:      	ldr	r5, [r11]
    d794:      	mov	r0, r5
    d798:      	bl	0xc608 <strchr@plt>     @ imm = #-0x1198
    d79c:      	mov	r10, r0
    d7a0:      	mov	r0, #10
    d7a4:      	bl	0xc8fc <malloc@plt>     @ imm = #-0xeb0
    d7a8:      	subs	r11, r0, #0
    d7ac:      	beq	0xd7c8 <_start+0x8ac>   @ imm = #0x14
    d7b0:      	ldr	r1, [pc, #0x4c4]        @ 0xdc7c <_start+0xd60>
    d7b4:      	mov	r6, r11
    d7b8:      	add	r12, pc, r1
    d7bc:      	ldm	r12, {r0, r1, r2}
    d7c0:      	stm	r6!, {r0, r1}
    d7c4:      	strh	r2, [r6]
    d7c8:      	cmp	r10, #0
    d7cc:      	beq	0xd83c <_start+0x920>   @ imm = #0x68
    d7d0:      	mov	r4, #0
    d7d4:      	mov	r6, r4
    d7d8:      	mov	r2, r5
    d7dc:      	add	r5, r10, #1
    d7e0:      	strb	r6, [r10]
    d7e4:      	mov	r0, r9
    d7e8:      	mov	r1, r11
    d7ec:      	add	r10, r4, #49
    d7f0:      	bl	0x11210 <wlxs_compositor_add_client+0x380> @ imm = #0x3a18
    d7f4:      	mov	r0, r5
    d7f8:      	mov	r1, #44
    d7fc:      	add	r4, r4, #1
    d800:      	bl	0xc608 <strchr@plt>     @ imm = #-0x1200
    d804:      	strb	r10, [r11, #0x8]
    d808:      	adds	r3, r0, #0
    d80c:      	mov	r10, r0
    d810:      	movne	r3, #1
    d814:      	cmp	r4, #1
    d818:      	movgt	r0, #0
    d81c:      	andle	r0, r3, #1
    d820:      	cmp	r0, #0
    d824:      	bne	0xd7d8 <_start+0x8bc>   @ imm = #-0x54
    d828:      	cmp	r4, #2
    d82c:      	movle	lr, r3
    d830:      	orrgt	lr, r3, #1
    d834:      	cmp	lr, #0
    d838:      	bne	0xdaac <_start+0xb90>   @ imm = #0x26c
    d83c:      	mov	r0, r9
    d840:      	mov	r2, r5
    d844:      	mov	r1, r11
    d848:      	bl	0x11210 <wlxs_compositor_add_client+0x380> @ imm = #0x39c0
    d84c:      	mov	r0, r11
    d850:      	bl	0xc728 <free@plt>       @ imm = #-0x1130
    d854:      	b	0xd600 <_start+0x6e4>   @ imm = #-0x25c
    d858:      	ldr	r11, [pc, #0x418]       @ 0xdc78 <_start+0xd5c>
    d85c:      	mov	r0, r9
    d860:      	ldr	r12, [sp, #0x18]
    d864:      	ldr	r2, [pc, #0x414]        @ 0xdc80 <_start+0xd64>
    d868:      	ldr	r6, [r12, r11]
    d86c:      	add	r1, pc, r2
    d870:      	ldr	r2, [r6]
    d874:      	bl	0x11210 <wlxs_compositor_add_client+0x380> @ imm = #0x3994
    d878:      	b	0xd600 <_start+0x6e4>   @ imm = #-0x280
    d87c:      	ldr	r6, [pc, #0x3f4]        @ 0xdc78 <_start+0xd5c>
    d880:      	mov	r0, r9
    d884:      	ldr	lr, [sp, #0x18]
    d888:      	ldr	r3, [pc, #0x3f4]        @ 0xdc84 <_start+0xd68>
    d88c:      	ldr	r4, [lr, r6]
    d890:      	add	r1, pc, r3
    d894:      	ldr	r2, [r4]
    d898:      	bl	0x11210 <wlxs_compositor_add_client+0x380> @ imm = #0x3970
    d89c:      	b	0xd600 <_start+0x6e4>   @ imm = #-0x2a4
    d8a0:      	mov	r0, #8
    d8a4:      	bl	0xc8fc <malloc@plt>     @ imm = #-0xfb0
    d8a8:      	subs	r4, r0, #0
    d8ac:      	ldrne	r0, [pc, #0x3d4]        @ 0xdc88 <_start+0xd6c>
    d8b0:      	addne	r5, pc, r0
    d8b4:      	ldmne	r5, {r0, r1}
    d8b8:      	stmne	r4, {r0, r1}
    d8bc:      	ldr	r10, [sp, #0x20]
    d8c0:      	cmp	r10, #0
    d8c4:      	beq	0xdb00 <_start+0xbe4>   @ imm = #0x234
    d8c8:      	ldr	r3, [sp, #0x20]
    d8cc:      	add	lr, r3, #48
    d8d0:      	strb	lr, [r4, #0x6]
    d8d4:      	ldr	lr, [pc, #0x39c]        @ 0xdc78 <_start+0xd5c>
    d8d8:      	mov	r0, r9
    d8dc:      	ldr	r11, [sp, #0x20]
    d8e0:      	mov	r1, r4
    d8e4:      	add	r2, r11, #1
    d8e8:      	str	r2, [sp, #0x20]
    d8ec:      	ldr	r12, [sp, #0x18]
    d8f0:      	ldr	r6, [r12, lr]
    d8f4:      	ldr	r2, [r6]
    d8f8:      	bl	0x11210 <wlxs_compositor_add_client+0x380> @ imm = #0x3910
    d8fc:      	mov	r0, r4
    d900:      	bl	0xc728 <free@plt>       @ imm = #-0x11e0
    d904:      	b	0xd600 <_start+0x6e4>   @ imm = #-0x30c
    d908:      	ldr	r4, [pc, #0x37c]        @ 0xdc8c <_start+0xd70>
    d90c:      	mov	r0, r9
    d910:      	ldr	r12, [pc, #0x378]       @ 0xdc90 <_start+0xd74>
    d914:      	add	r1, pc, r4
    d918:      	add	r2, pc, r12
    d91c:      	bl	0x11210 <wlxs_compositor_add_client+0x380> @ imm = #0x38ec
    d920:      	b	0xd600 <_start+0x6e4>   @ imm = #-0x328
    d924:      	ldr	r6, [pc, #0x34c]        @ 0xdc78 <_start+0xd5c>
    d928:      	mov	r0, r9
    d92c:      	ldr	r10, [sp, #0x18]
    d930:      	ldr	r5, [pc, #0x35c]        @ 0xdc94 <_start+0xd78>
    d934:      	ldr	r3, [r10, r6]
    d938:      	add	r1, pc, r5
    d93c:      	ldr	r2, [r3]
    d940:      	bl	0x11210 <wlxs_compositor_add_client+0x380> @ imm = #0x38c8
    d944:      	b	0xd600 <_start+0x6e4>   @ imm = #-0x34c
    d948:      	mov	r0, r9
    d94c:      	ldr	r1, [sp, #0x28]
    d950:      	mov	r2, #1
    d954:      	bl	0x1163c <wlxs_config_set_flag> @ imm = #0x3ce0
    d958:      	b	0xd600 <_start+0x6e4>   @ imm = #-0x360
    d95c:      	ldr	lr, [pc, #0x314]        @ 0xdc78 <_start+0xd5c>
    d960:      	mov	r0, r9
    d964:      	ldr	r11, [sp, #0x18]
    d968:      	ldr	r1, [sp, #0x30]
    d96c:      	ldr	r2, [r11, lr]
    d970:      	ldr	r2, [r2]
    d974:      	bl	0x11210 <wlxs_compositor_add_client+0x380> @ imm = #0x3894
    d978:      	b	0xd600 <_start+0x6e4>   @ imm = #-0x380
    d97c:      	mov	r0, #9
    d980:      	bl	0xc8fc <malloc@plt>     @ imm = #-0x108c
    d984:      	subs	r4, r0, #0
    d988:      	beq	0xd9a4 <_start+0xa88>   @ imm = #0x14
    d98c:      	ldr	r0, [pc, #0x304]        @ 0xdc98 <_start+0xd7c>
    d990:      	mov	r12, r4
    d994:      	add	r1, pc, r0
    d998:      	ldm	r1, {r0, r1, r2}
    d99c:      	stm	r12!, {r0, r1}
    d9a0:      	strb	r2, [r12]
    d9a4:      	ldr	r6, [sp, #0x1c]
    d9a8:      	cmp	r6, #0
    d9ac:      	beq	0xdaec <_start+0xbd0>   @ imm = #0x138
    d9b0:      	ldr	r5, [sp, #0x1c]
    d9b4:      	add	r10, r5, #48
    d9b8:      	strb	r10, [r4, #0x7]
    d9bc:      	ldr	r11, [sp, #0x1c]
    d9c0:      	mov	r0, r9
    d9c4:      	ldr	lr, [pc, #0x2ac]        @ 0xdc78 <_start+0xd5c>
    d9c8:      	mov	r1, r4
    d9cc:      	add	r2, r11, #1
    d9d0:      	str	r2, [sp, #0x1c]
    d9d4:      	b	0xd8ec <_start+0x9d0>   @ imm = #-0xf0
    d9d8:      	ldr	r8, [sp, #0x10]
    d9dc:      	ldr	r0, [pc, #0x2b8]        @ 0xdc9c <_start+0xd80>
    d9e0:      	ldr	r4, [r8]
    d9e4:      	add	r0, pc, r0
    d9e8:      	bl	0xc9bc <puts@plt>       @ imm = #-0x1034
    d9ec:      	ldr	r1, [pc, #0x2ac]        @ 0xdca0 <_start+0xd84>
    d9f0:      	add	r0, pc, r1
    d9f4:      	mov	r1, r4
    d9f8:      	bl	0xc878 <printf@plt>     @ imm = #-0x1188
    d9fc:      	cmp	r7, #0
    da00:      	beq	0xda68 <_start+0xb4c>   @ imm = #0x60
    da04:      	ldr	r5, [pc, #0x298]        @ 0xdca4 <_start+0xd88>
    da08:      	add	r4, sp, #360
    da0c:      	ldr	r3, [pc, #0x294]        @ 0xdca8 <_start+0xd8c>
    da10:      	add	r11, sp, #340
    da14:      	ldr	lr, [pc, #0x290]        @ 0xdcac <_start+0xd90>
    da18:      	add	r10, pc, r5
    da1c:      	add	r8, pc, r3
    da20:      	add	r5, sp, #64
    da24:      	add	r6, pc, lr
    da28:      	ldrb	r3, [r11, #0xc]
    da2c:      	mov	r1, #26
    da30:      	str	r7, [sp]
    da34:      	mov	r2, r10
    da38:      	mov	r0, r5
    da3c:      	bl	0xca70 <snprintf@plt>   @ imm = #-0xfd4
    da40:      	ldr	r7, [r11, #0x4]
    da44:      	ldr	r3, [r11, #0x10]
    da48:      	mov	r0, r8
    da4c:      	mov	r1, r5
    da50:      	mov	r11, r4
    da54:      	ldrb	r2, [r6, r7]
    da58:      	bl	0xc878 <printf@plt>     @ imm = #-0x11e8
    da5c:      	ldr	r7, [r4], #20
    da60:      	cmp	r7, #0
    da64:      	bne	0xda28 <_start+0xb0c>   @ imm = #-0x44
    da68:      	ldr	r2, [pc, #0x240]        @ 0xdcb0 <_start+0xd94>
    da6c:      	add	r0, pc, r2
    da70:      	bl	0xc9bc <puts@plt>       @ imm = #-0x10bc
    da74:      	ldr	r12, [pc, #0x238]       @ 0xdcb4 <_start+0xd98>
    da78:      	add	r0, pc, r12
    da7c:      	bl	0xc9bc <puts@plt>       @ imm = #-0x10c8
    da80:      	ldr	r0, [pc, #0x230]        @ 0xdcb8 <_start+0xd9c>
    da84:      	add	r0, pc, r0
    da88:      	bl	0xc9bc <puts@plt>       @ imm = #-0x10d4
    da8c:      	ldr	r1, [pc, #0x228]        @ 0xdcbc <_start+0xda0>
    da90:      	mov	r0, r9
    da94:      	mov	r2, #1
    da98:      	add	r1, pc, r1
    da9c:      	bl	0x1163c <wlxs_config_set_flag> @ imm = #0x3b98
    daa0:      	mov	r0, r9
    daa4:      	add	sp, sp, #604
    daa8:      	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}
    daac:      	ldr	r1, [pc, #0x20c]        @ 0xdcc0 <_start+0xda4>
    dab0:      	mov	r2, r10
    dab4:      	add	r1, pc, r1
    dab8:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0x10de0
    dabc:      	mov	r0, r11
    dac0:      	bl	0xc728 <free@plt>       @ imm = #-0x13a0
    dac4:      	b	0xd600 <_start+0x6e4>   @ imm = #-0x4cc
    dac8:      	ldr	r10, [pc, #0x1a8]       @ 0xdc78 <_start+0xd5c>
    dacc:      	mov	r0, r4
    dad0:      	ldr	r12, [sp, #0x18]
    dad4:      	ldr	r11, [pc, #0x1e8]       @ 0xdcc4 <_start+0xda8>
    dad8:      	ldr	r5, [r12, r10]
    dadc:      	add	r1, pc, r11
    dae0:      	ldr	r2, [r5]
    dae4:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0x10db4
    dae8:      	b	0xd5ac <_start+0x690>   @ imm = #-0x544
    daec:      	ldr	r3, [pc, #0x1d4]        @ 0xdcc8 <_start+0xdac>
    daf0:      	mov	r0, r9
    daf4:      	add	r1, pc, r3
    daf8:      	bl	0x1115c <wlxs_compositor_add_client+0x2cc> @ imm = #0x365c
    dafc:      	b	0xd9bc <_start+0xaa0>   @ imm = #-0x148
    db00:      	ldr	r1, [pc, #0x1c4]        @ 0xdccc <_start+0xdb0>
    db04:      	mov	r0, r9
    db08:      	add	r1, pc, r1
    db0c:      	bl	0x1115c <wlxs_compositor_add_client+0x2cc> @ imm = #0x3648
    db10:      	b	0xd8d4 <_start+0x9b8>   @ imm = #-0x244
    db14:      	mov	r0, r11
    db18:      	str	r1, [sp, #0x8]
    db1c:      	bl	0xc7d0 <strlen@plt>     @ imm = #-0x1354
    db20:      	add	r5, r10, #1
    db24:      	ldr	r1, [sp, #0x38]
    db28:      	mov	r2, #109
    db2c:      	mov	r10, r0
    db30:      	add	r0, r0, #3
    db34:      	bl	0x1eb90 <wmalloc_real>  @ imm = #0x11054
    db38:      	mov	r1, r11
    db3c:      	mov	r2, r10
    db40:      	mov	r6, r0
    db44:      	bl	0xc5d8 <strncpy@plt>    @ imm = #-0x1574
    db48:      	ldr	r2, [sp, #0x8]
    db4c:      	mov	r0, r5
    db50:      	mov	r1, #44
    db54:      	strb	r2, [r6, r10]
    db58:      	str	r2, [sp, #0x8]
    db5c:      	bl	0xc608 <strchr@plt>     @ imm = #-0x155c
    db60:      	add	r2, r6, r10
    db64:      	ldr	r4, [sp, #0x8]
    db68:      	cmp	r0, #0
    db6c:      	beq	0xdc10 <_start+0xcf4>   @ imm = #0x9c
    db70:      	add	r3, r10, #1
    db74:      	mov	r11, r4
    db78:      	add	lr, r6, r3
    db7c:      	mov	r12, #46
    db80:      	strb	r12, [r6, r10]
    db84:      	mov	r10, r4
    db88:      	strb	r4, [r2, #0x2]
    db8c:      	mov	r4, lr
    db90:      	mov	r1, #48
    db94:      	strb	r1, [r2, #0x1]
    db98:      	mov	r2, r5
    db9c:      	add	r5, r0, #1
    dba0:      	strb	r10, [r0]
    dba4:      	mov	r1, r6
    dba8:      	mov	r0, r9
    dbac:      	bl	0x11210 <wlxs_compositor_add_client+0x380> @ imm = #0x365c
    dbb0:      	add	r2, r11, #49
    dbb4:      	mov	r0, r5
    dbb8:      	mov	r1, #44
    dbbc:      	strb	r2, [r4]
    dbc0:      	add	r11, r11, #1
    dbc4:      	bl	0xc608 <strchr@plt>     @ imm = #-0x15c4
    dbc8:      	cmp	r11, #8
    dbcc:      	movgt	r12, #0
    dbd0:      	movle	r12, #1
    dbd4:      	cmp	r0, #0
    dbd8:      	moveq	r12, #0
    dbdc:      	cmp	r12, #0
    dbe0:      	bne	0xdb98 <_start+0xc7c>   @ imm = #-0x50
    dbe4:      	cmp	r0, #0
    dbe8:      	mov	r10, r0
    dbec:      	beq	0xdc10 <_start+0xcf4>   @ imm = #0x1c
    dbf0:      	mov	r0, r12
    dbf4:      	ldr	r1, [sp, #0x3c]
    dbf8:      	mov	r2, r6
    dbfc:      	mov	r3, r5
    dc00:      	str	r12, [sp, #0x8]
    dc04:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0x10c94
    dc08:      	ldr	r0, [sp, #0x8]
    dc0c:      	strb	r0, [r10]
    dc10:      	mov	r0, r9
    dc14:      	mov	r2, r5
    dc18:      	mov	r1, r6
    dc1c:      	bl	0x11210 <wlxs_compositor_add_client+0x380> @ imm = #0x35ec
    dc20:      	mov	r0, r6
    dc24:      	bl	0xc728 <free@plt>       @ imm = #-0x1504
    dc28:      	b	0xd600 <_start+0x6e4>   @ imm = #-0x630
    dc2c:      	add	r0, sp, #92
    dc30:      	add	r8, sp, #132
    dc34:      	str	r0, [sp, #0xc]
    dc38:      	mov	r2, r8
    dc3c:      	mov	r11, r0
    dc40:      	b	0xd570 <_start+0x654>   @ imm = #-0x6d8
    dc44:      	mov	r1, r11
    dc48:      	mov	r0, r9
    dc4c:      	mov	r2, #1
    dc50:      	bl	0x1163c <wlxs_config_set_flag> @ imm = #0x39e4
    dc54:      	b	0xd600 <_start+0x6e4>   @ imm = #-0x65c
    dc58:      	andeq	lr, r1, r0, lsl r8
    dc5c:      	andeq	lr, r1, r12, asr r5
    dc60:      	strdeq	r1, r2, [r1], -r4
    dc64:      	muleq	r1, r12, r11
    dc68:      	andeq	r1, r1, r8, lsr #23
    dc6c:      	andeq	r1, r1, r12, ror r11
    dc70:      	andeq	r1, r1, r0, ror #22
    dc74:      	andeq	r1, r1, r12, asr #22
    dc78:      	andeq	r0, r0, r8, lsl #5
    dc7c:      	andeq	r1, r1, r0, asr #18
    dc80:      	andeq	r1, r1, r12, asr #16
    dc84:      	strheq	r1, [r1], -r4
    dc88:      	andeq	r1, r1, r12, lsl r8
    dc8c:      	andeq	r1, r1, r8, asr #15
    dc90:      	ldrdeq	r1, r2, [r1], -r8
    dc94:      	muleq	r1, r0, r7
    dc98:      	andeq	r1, r1, r12, lsl #15
    dc9c:      	strdeq	r1, r2, [r1], -r12
    dca0:      	andeq	r1, r1, r8, lsl #16
    dca4:      	strheq	r1, [r1], -r8
    dca8:      	andeq	r1, r1, r0, asr #17
    dcac:      	andeq	r1, r1, r12, asr #17
    dcb0:      	andeq	r1, r1, r4, lsr #15
    dcb4:      	ldrdeq	r1, r2, [r1], -r0
    dcb8:      	andeq	r1, r1, r0, lsl #16
    dcbc:      	andeq	r1, r1, r12, lsr #16
    dcc0:      	andeq	r1, r1, r0, asr r6
    dcc4:      	andeq	r1, r1, r0, asr #11
    dcc8:      	andeq	r1, r1, r8, lsr r6
    dccc:      	andeq	r1, r1, r12, asr #11
    dcd0:      	push	{r4, r5, r6, r7, r8, lr}
    dcd4:      	mov	r5, r1
    dcd8:      	ldr	r4, [r0, #0x14]
    dcdc:      	cmp	r4, #0
    dce0:      	addne	r8, r0, #16
    dce4:      	bne	0xdd5c <_start+0xe40>   @ imm = #0x70
    dce8:      	b	0xdd88 <_start+0xe6c>   @ imm = #0x98
    dcec:      	ldr	r6, [r4, #0x1c]
    dcf0:      	mov	r0, r4
    dcf4:      	ldr	r3, [r4, #0x20]
    dcf8:      	ldr	r1, [r5, #0x18]
    dcfc:      	ldr	r2, [r5, #0x1c]
    dd00:      	cmp	r1, r6
    dd04:      	strle	r1, [r5, #0x18]
    dd08:      	strgt	r6, [r5, #0x18]
    dd0c:      	cmp	r2, r3
    dd10:      	strle	r2, [r5, #0x1c]
    dd14:      	strgt	r3, [r5, #0x1c]
    dd18:      	bl	0x142d0 <wlxs_output_get_width> @ imm = #0x65b0
    dd1c:      	ldr	r12, [r5, #0x20]
    dd20:      	ldr	r7, [r4, #0x20]
    dd24:      	add	r6, r0, r6
    dd28:      	mov	r0, r4
    dd2c:      	cmp	r12, r6
    dd30:      	strge	r12, [r5, #0x20]
    dd34:      	strlt	r6, [r5, #0x20]
    dd38:      	bl	0x14354 <wlxs_output_get_height> @ imm = #0x6614
    dd3c:      	ldr	r1, [r5, #0x24]
    dd40:      	ldr	r4, [r4, #0x4]
    dd44:      	add	r0, r0, r7
    dd48:      	cmp	r1, r0
    dd4c:      	strge	r1, [r5, #0x24]
    dd50:      	strlt	r0, [r5, #0x24]
    dd54:      	cmp	r4, #0
    dd58:      	beq	0xdd70 <_start+0xe54>   @ imm = #0x10
    dd5c:      	cmp	r8, r4
    dd60:      	bne	0xdcec <_start+0xdd0>   @ imm = #-0x7c
    dd64:      	mov	r0, r5
    dd68:      	pop	{r4, r5, r6, r7, r8, lr}
    dd6c:      	b	0x13540 <wlxs_load_image+0xbd8> @ imm = #0x57cc
    dd70:      	ldr	r8, [pc, #0x28]         @ 0xdda0 <_start+0xe84>
    dd74:      	mov	r2, #142
    dd78:      	ldr	lr, [pc, #0x24]         @ 0xdda4 <_start+0xe88>
    dd7c:      	add	r0, pc, r8
    dd80:      	add	r1, pc, lr
    dd84:      	bl	0x1ea54 <npe_abort>     @ imm = #0x10cc8
    dd88:      	ldr	r5, [pc, #0x18]         @ 0xdda8 <_start+0xe8c>
    dd8c:      	mov	r2, #142
    dd90:      	ldr	r3, [pc, #0x14]         @ 0xddac <_start+0xe90>
    dd94:      	add	r0, pc, r5
    dd98:      	add	r1, pc, r3
    dd9c:      	bl	0x1ea54 <npe_abort>     @ imm = #0x10cb0
    dda0:      	andeq	r1, r1, r12, lsr r10
    dda4:      	andeq	r1, r1, r8, lsr #20
    dda8:      	strdeq	r1, r2, [r1], -r4
    ddac:      	andeq	r1, r1, r0, lsl r10
    ddb0:      	push	{r3, lr}
    ddb4:      	bl	0xcaf4 <strcmp@plt>     @ imm = #-0x12c8
    ddb8:      	rsbs	r0, r0, #1
    ddbc:      	movlo	r0, #0
    ddc0:      	pop	{r3, pc}
    ddc4:      	push	{r4, lr}
    ddc8:      	mov	r4, r1
    ddcc:      	bl	0xc728 <free@plt>       @ imm = #-0x16ac
    ddd0:      	mov	r0, r4
    ddd4:      	pop	{r4, lr}
    ddd8:      	b	0xc728 <free@plt>       @ imm = #-0x16b8
    dddc:      	b	0x1dc68 <hash_str>      @ imm = #0xfe84
    dde0:      	b	0x1dc68 <hash_str>      @ imm = #0xfe80
    dde4:      	ldr	r12, [pc, #0x48]        @ 0xde34 <_start+0xf18>
    dde8:      	mov	r2, #1
    ddec:      	push	{r4, r5, r6, lr}
    ddf0:      	add	r12, pc, r12
    ddf4:      	ldr	lr, [pc, #0x3c]         @ 0xde38 <_start+0xf1c>
    ddf8:      	mov	r4, r1
    ddfc:      	mov	r5, r0
    de00:      	ldr	r1, [r12, lr]
    de04:      	bl	0xc824 <wl_resource_create@plt> @ imm = #-0x15e8
    de08:      	cmp	r0, #0
    de0c:      	beq	0xde28 <_start+0xf0c>   @ imm = #0x14
    de10:      	ldr	r1, [pc, #0x24]         @ 0xde3c <_start+0xf20>
    de14:      	mov	r2, r4
    de18:      	mov	r3, #0
    de1c:      	add	r1, pc, r1
    de20:      	pop	{r4, r5, r6, lr}
    de24:      	b	0xc74c <wl_resource_set_implementation@plt> @ imm = #-0x16e0
    de28:      	mov	r0, r5
    de2c:      	pop	{r4, r5, r6, lr}
    de30:      	b	0xc4f4 <wl_client_post_no_memory@plt> @ imm = #-0x1944
    de34:      	andeq	sp, r1, r4, lsr r12
    de38:      	andeq	r0, r0, r4, lsl #5
    de3c:      	andeq	sp, r1, r0, ror r10
    de40:      	mov	r0, r1
    de44:      	b	0xc614 <wl_resource_destroy@plt> @ imm = #-0x1838
    de48:      	push	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
    de4c:      	sub	sp, sp, #12
    de50:      	mov	r10, r0
    de54:      	mov	r0, r3
    de58:      	mov	r7, r3
    de5c:      	mov	r5, r1
    de60:      	mov	r9, r2
    de64:      	ldr	r6, [sp, #0x30]
    de68:      	bl	0xc674 <wl_resource_get_user_data@plt> @ imm = #-0x17fc
    de6c:      	mov	r4, r0
    de70:      	mov	r0, r6
    de74:      	bl	0xc674 <wl_resource_get_user_data@plt> @ imm = #-0x1808
    de78:      	mov	r8, r0
    de7c:      	add	r0, r4, #24
    de80:      	bl	0xc92c <wl_list_empty@plt> @ imm = #-0x155c
    de84:      	subs	r11, r0, #0
    de88:      	beq	0xded4 <_start+0xfb8>   @ imm = #0x44
    de8c:      	ldr	r3, [r4, #0x14]
    de90:      	cmp	r3, #0
    de94:      	beq	0xdefc <_start+0xfe0>   @ imm = #0x60
    de98:      	mov	r0, r5
    de9c:      	ldr	r9, [pc, #0xe8]         @ 0xdf8c <_start+0x1070>
    dea0:      	bl	0xc9c8 <wl_resource_get_id@plt> @ imm = #-0x14e0
    dea4:      	ldr	r12, [r4, #0x14]
    dea8:      	mov	r7, r0
    deac:      	ldr	r0, [r12, #0x10]
    deb0:      	bl	0xc9c8 <wl_resource_get_id@plt> @ imm = #-0x14f0
    deb4:      	mov	r3, r7
    deb8:      	mov	r1, #0
    debc:      	add	r2, pc, r9
    dec0:      	str	r0, [sp, #0x30]
    dec4:      	mov	r0, r5
    dec8:      	add	sp, sp, #12
    decc:      	pop	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
    ded0:      	b	0xc5cc <wl_resource_post_error@plt> @ imm = #-0x190c
    ded4:      	mov	r0, r5
    ded8:      	ldr	r4, [pc, #0xb0]         @ 0xdf90 <_start+0x1074>
    dedc:      	bl	0xc9c8 <wl_resource_get_id@plt> @ imm = #-0x151c
    dee0:      	mov	r1, r11
    dee4:      	add	r2, pc, r4
    dee8:      	mov	r3, r0
    deec:      	mov	r0, r5
    def0:      	add	sp, sp, #12
    def4:      	pop	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
    def8:      	b	0xc5cc <wl_resource_post_error@plt> @ imm = #-0x1934
    defc:      	mov	r1, r9
    df00:      	mov	r2, r8
    df04:      	mov	r0, r4
    df08:      	bl	0x1b71c <wlxs_surface_create_subsurface> @ imm = #0xd80c
    df0c:      	ldr	r1, [r4, #0x14]
    df10:      	cmp	r1, #0
    df14:      	beq	0xdf7c <_start+0x1060>  @ imm = #0x60
    df18:      	ldr	r10, [r1, #0x8]
    df1c:      	cmp	r10, #0
    df20:      	beq	0xdf34 <_start+0x1018>  @ imm = #0xc
    df24:      	mov	r0, r4
    df28:      	add	sp, sp, #12
    df2c:      	pop	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
    df30:      	b	0x1a794 <wlxs_surface_damage> @ imm = #0xc85c
    df34:      	mov	r0, r6
    df38:      	ldr	r6, [r1, #0x10]
    df3c:      	bl	0xc9c8 <wl_resource_get_id@plt> @ imm = #-0x157c
    df40:      	mov	r5, r0
    df44:      	mov	r0, r7
    df48:      	bl	0xc9c8 <wl_resource_get_id@plt> @ imm = #-0x1588
    df4c:      	ldr	r2, [pc, #0x40]         @ 0xdf94 <_start+0x1078>
    df50:      	mov	r3, r5
    df54:      	mov	r1, r10
    df58:      	add	r2, pc, r2
    df5c:      	str	r0, [sp]
    df60:      	mov	r0, r6
    df64:      	bl	0xc5cc <wl_resource_post_error@plt> @ imm = #-0x19a0
    df68:      	ldr	r0, [r4, #0x14]
    df6c:      	ldr	r0, [r0, #0x10]
    df70:      	add	sp, sp, #12
    df74:      	pop	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
    df78:      	b	0xc614 <wl_resource_destroy@plt> @ imm = #-0x196c
    df7c:      	mov	r0, r10
    df80:      	add	sp, sp, #12
    df84:      	pop	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
    df88:      	b	0xc4f4 <wl_client_post_no_memory@plt> @ imm = #-0x1a9c
    df8c:      	andeq	r1, r1, r4, lsr r9
    df90:      	andeq	r1, r1, r8, ror #17
    df94:      	andeq	r1, r1, r0, asr #17
    df98:      	push	{r4, lr}
    df9c:      	mov	r4, r1
    dfa0:      	mov	r1, r2
    dfa4:      	bl	0xd404 <_start+0x4e8>   @ imm = #-0xba8
    dfa8:      	cmp	r0, #0
    dfac:      	popne	{r4, pc}
    dfb0:      	mov	r0, r4
    dfb4:      	pop	{r4, lr}
    dfb8:      	b	0xc9a4 <wl_resource_post_no_memory@plt> @ imm = #-0x161c
    dfbc:      	push	{r4, r5, r6, r7, r8, r9, lr}
    dfc0:      	sub	sp, sp, #28
    dfc4:      	add	r3, sp, #24
    dfc8:      	mov	r4, #0
    dfcc:      	mov	r5, r1
    dfd0:      	mov	r6, r2
    dfd4:      	str	r4, [r3, #-0x4]!
    dfd8:      	mov	r8, r0
    dfdc:      	mov	r1, r3
    dfe0:      	mov	r0, r2
    dfe4:      	mov	r2, r4
    dfe8:      	str	r4, [sp, #0xc]
    dfec:      	str	r4, [sp, #0x10]
    dff0:      	bl	0xc854 <strtol@plt>     @ imm = #-0x17a4
    dff4:      	ldr	r1, [pc, #0x13c]        @ 0xe138 <_start+0x121c>
    dff8:      	add	r2, sp, #12
    dffc:      	add	r3, sp, #16
    e000:      	add	r1, pc, r1
    e004:      	mov	r9, r0
    e008:      	mov	r0, r5
    e00c:      	bl	0xc7dc <sscanf@plt>     @ imm = #-0x1838
    e010:      	cmp	r0, #2
    e014:      	mov	r7, r0
    e018:      	bne	0xe0b4 <_start+0x1198>  @ imm = #0x94
    e01c:      	ldr	r0, [sp, #0x14]
    e020:      	cmp	r0, #0
    e024:      	beq	0xe034 <_start+0x1118>  @ imm = #0x8
    e028:      	ldrb	r4, [r0]
    e02c:      	cmp	r4, #0
    e030:      	beq	0xe060 <_start+0x1144>  @ imm = #0x28
    e034:      	ldr	r8, [pc, #0x100]        @ 0xe13c <_start+0x1220>
    e038:      	mov	r0, #0
    e03c:      	ldr	r2, [sp, #0xc]
    e040:      	ldr	r3, [sp, #0x10]
    e044:      	add	r1, pc, r8
    e048:      	str	r6, [sp]
    e04c:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0x1084c
    e050:      	ldr	r0, [sp, #0xc]
    e054:      	bl	0xc728 <free@plt>       @ imm = #-0x1934
    e058:      	add	sp, sp, #28
    e05c:      	pop	{r4, r5, r6, r7, r8, r9, pc}
    e060:      	ldr	r0, [r8, #0x44]
    e064:      	ldr	r1, [sp, #0xc]
    e068:      	bl	0x1e200 <ht_get>        @ imm = #0x10190
    e06c:      	ldr	r3, [sp, #0x10]
    e070:      	ldr	r2, [sp, #0xc]
    e074:      	cmp	r3, #5
    e078:      	mov	r5, r0
    e07c:      	bhi	0xe0d8 <_start+0x11bc>  @ imm = #0x54
    e080:      	ldr	r6, [pc, #0xb8]         @ 0xe140 <_start+0x1224>
    e084:      	mov	r0, r7
    e088:      	str	r9, [sp]
    e08c:      	add	r1, pc, r6
    e090:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0x10808
    e094:      	cmp	r5, #0
    e098:      	beq	0xe100 <_start+0x11e4>  @ imm = #0x60
    e09c:      	ldr	r0, [sp, #0xc]
    e0a0:      	ldr	r3, [sp, #0x10]
    e0a4:      	str	r9, [r5, r3, lsl #2]
    e0a8:      	bl	0xc728 <free@plt>       @ imm = #-0x1988
    e0ac:      	add	sp, sp, #28
    e0b0:      	pop	{r4, r5, r6, r7, r8, r9, pc}
    e0b4:      	ldr	r9, [pc, #0x88]         @ 0xe144 <_start+0x1228>
    e0b8:      	mov	r0, r4
    e0bc:      	mov	r2, r5
    e0c0:      	add	r1, pc, r9
    e0c4:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0x107d4
    e0c8:      	ldr	r0, [sp, #0xc]
    e0cc:      	bl	0xc728 <free@plt>       @ imm = #-0x19ac
    e0d0:      	add	sp, sp, #28
    e0d4:      	pop	{r4, r5, r6, r7, r8, r9, pc}
    e0d8:      	ldr	lr, [pc, #0x68]         @ 0xe148 <_start+0x122c>
    e0dc:      	mov	r12, #5
    e0e0:      	mov	r0, r4
    e0e4:      	str	r12, [sp]
    e0e8:      	add	r1, pc, lr
    e0ec:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0x107ac
    e0f0:      	ldr	r0, [sp, #0xc]
    e0f4:      	bl	0xc728 <free@plt>       @ imm = #-0x19d4
    e0f8:      	add	sp, sp, #28
    e0fc:      	pop	{r4, r5, r6, r7, r8, r9, pc}
    e100:      	ldr	r2, [pc, #0x44]         @ 0xe14c <_start+0x1230>
    e104:      	mov	r1, #24
    e108:      	movw	r3, #0x271
    e10c:      	mov	r0, #1
    e110:      	add	r2, pc, r2
    e114:      	bl	0x1eb6c <wcalloc_real>  @ imm = #0x10a50
    e118:      	ldr	r1, [sp, #0xc]
    e11c:      	mov	r2, r0
    e120:      	mov	r5, r0
    e124:      	ldr	r0, [r8, #0x44]
    e128:      	bl	0x1dd58 <ht_set>        @ imm = #0xfc28
    e12c:      	mov	r0, r4
    e130:      	str	r4, [sp, #0xc]
    e134:      	b	0xe0a0 <_start+0x1184>  @ imm = #-0x9c
    e138:      	andeq	r1, r1, r12, asr r8
    e13c:      	andeq	r1, r1, r12, asr r8
    e140:      	andeq	r1, r1, r4, asr #16
    e144:      	strheq	r1, [r1], -r8
    e148:      	andeq	r1, r1, r4, lsl #16
    e14c:      	muleq	r1, r8, r6
    e150:      	push	{r4, lr}
    e154:      	mov	r4, r0
    e158:      	ldr	r0, [r0, #0x28]
    e15c:      	cmp	r0, #0
    e160:      	beq	0xe1ac <_start+0x1290>  @ imm = #0x44
    e164:      	ldr	r1, [r1]
    e168:      	cmp	r1, #0
    e16c:      	blt	0xe1ac <_start+0x1290>  @ imm = #0x38
    e170:      	ldr	r2, [r2]
    e174:      	cmp	r2, #0
    e178:      	blt	0xe1ac <_start+0x1290>  @ imm = #0x2c
    e17c:      	ldr	r3, [r4, #0x20]
    e180:      	cmp	r1, r3
    e184:      	bge	0xe1ac <_start+0x1290>  @ imm = #0x20
    e188:      	ldr	r12, [r4, #0x24]
    e18c:      	cmp	r2, r12
    e190:      	bge	0xe1ac <_start+0x1290>  @ imm = #0x14
    e194:      	bl	0x14db0 <wlxs_buffer_get_pixel> @ imm = #0x6c14
    e198:      	ldr	r1, [r4, #0xe0]
    e19c:      	cmp	r1, r0, lsr #24
    e1a0:      	bhi	0xe1ac <_start+0x1290>  @ imm = #0x4
    e1a4:      	mov	r0, r4
    e1a8:      	pop	{r4, pc}
    e1ac:      	mov	r0, #0
    e1b0:      	pop	{r4, pc}
    e1b4:      	ldr	r3, [r0, #0x8]
    e1b8:      	push	{r4, r5, r6, r7, r8, r9, r10, lr}
    e1bc:      	cmp	r3, #0
    e1c0:      	sub	sp, sp, #8
    e1c4:      	mov	r5, r0
    e1c8:      	mov	r8, r1
    e1cc:      	mov	r9, r2
    e1d0:      	beq	0xe288 <_start+0x136c>  @ imm = #0xb0
    e1d4:      	lsrs	r3, r3, #2
    e1d8:      	addne	r6, sp, #4
    e1dc:      	movne	r3, #0
    e1e0:      	movne	r4, r3
    e1e4:      	bne	0xe244 <_start+0x1328>  @ imm = #0x58
    e1e8:      	b	0xe27c <_start+0x1360>  @ imm = #0x8c
    e1ec:      	ldr	r3, [r7]
    e1f0:      	ldr	r10, [r8]
    e1f4:      	ldr	lr, [r9]
    e1f8:      	ldr	r12, [r7, #0x4]
    e1fc:      	rsb	r10, r3, r10
    e200:      	ldr	r0, [r7, #0xc]
    e204:      	str	r10, [sp]
    e208:      	rsb	r7, r12, lr
    e20c:      	str	r7, [sp, #0x4]
    e210:      	bl	0xe1b4 <_start+0x1298>  @ imm = #-0x64
    e214:      	cmp	r0, #0
    e218:      	beq	0xe230 <_start+0x1314>  @ imm = #0x10
    e21c:      	ldm	sp, {r2, r3}
    e220:      	cmp	r0, #0
    e224:      	str	r2, [r8]
    e228:      	str	r3, [r9]
    e22c:      	bne	0xe274 <_start+0x1358>  @ imm = #0x40
    e230:      	ldr	r2, [r5, #0x8]
    e234:      	add	r4, r4, #1
    e238:      	mov	r3, r4
    e23c:      	cmp	r4, r2, lsr #2
    e240:      	bhs	0xe27c <_start+0x1360>  @ imm = #0x34
    e244:      	ldr	r0, [r5, #0x10]
    e248:      	mov	r1, sp
    e24c:      	mov	r2, r6
    e250:      	ldr	r7, [r0, r3, lsl #2]
    e254:      	cmp	r7, #0
    e258:      	bne	0xe1ec <_start+0x12d0>  @ imm = #-0x74
    e25c:      	mov	r0, r5
    e260:      	mov	r1, r8
    e264:      	mov	r2, r9
    e268:      	bl	0xe150 <_start+0x1234>  @ imm = #-0x120
    e26c:      	cmp	r0, #0
    e270:      	beq	0xe230 <_start+0x1314>  @ imm = #-0x48
    e274:      	add	sp, sp, #8
    e278:      	pop	{r4, r5, r6, r7, r8, r9, r10, pc}
    e27c:      	mov	r0, #0
    e280:      	add	sp, sp, #8
    e284:      	pop	{r4, r5, r6, r7, r8, r9, r10, pc}
    e288:      	bl	0xe150 <_start+0x1234>  @ imm = #-0x140
    e28c:      	add	sp, sp, #8
    e290:      	pop	{r4, r5, r6, r7, r8, r9, r10, pc}
    e294:      	ldr	r0, [r0]
    e298:      	b	0xcaac <wl_display_flush_clients@plt> @ imm = #-0x17f4
    e29c:      	push	{r4, r5, r6, r7, r8, r10, r11, lr}
    e2a0:      	subs	r8, r1, #0
    e2a4:      	sub	sp, sp, #88
    e2a8:      	beq	0xe328 <_start+0x140c>  @ imm = #0x78
    e2ac:      	mov	r1, r0
    e2b0:      	mov	r2, sp
    e2b4:      	mov	r0, #3
    e2b8:      	bl	0xc548 <__xstat@plt>    @ imm = #-0x1d78
    e2bc:      	cmp	r0, #0
    e2c0:      	bne	0xe318 <_start+0x13fc>  @ imm = #0x50
    e2c4:      	ldrd	r4, r5, [sp, #32]
    e2c8:      	bic	r3, r5, #4080
    e2cc:      	lsr	r10, r4, #12
    e2d0:      	lsr	r6, r4, #8
    e2d4:      	orr	r1, r10, r5, lsl #20
    e2d8:      	orr	r2, r6, r5, lsl #24
    e2dc:      	bic	r7, r1, #255
    e2e0:      	ubfx	r11, r2, #0x0, #0xc
    e2e4:      	uxtb	r4, r4
    e2e8:      	bic	r5, r3, #15
    e2ec:      	vdup.32	d0, r7
    e2f0:      	orr	lr, r4, r11, lsl #8
    e2f4:      	vshr.u64	d1, d0, #0x20
    e2f8:      	vshl.i64	d2, d1, #0xc
    e2fc:      	vmov	r6, r7, d2
    e300:      	orr	r10, r0, r6
    e304:      	orr	r3, r5, r7
    e308:      	orr	r2, r10, lr
    e30c:      	strd	r2, r3, [r8]
    e310:      	add	sp, sp, #88
    e314:      	pop	{r4, r5, r6, r7, r8, r10, r11, pc}
    e318:      	vmov.i32	d16, #0x0
    e31c:      	mvn	r0, #0
    e320:      	vstr	d16, [r8]
    e324:      	b	0xe310 <_start+0x13f4>  @ imm = #-0x1c
    e328:      	ldr	r0, [pc, #0x18]         @ 0xe348 <_start+0x142c>
    e32c:      	mov	r2, #92
    e330:      	ldr	r8, [pc, #0x14]         @ 0xe34c <_start+0x1430>
    e334:      	ldr	r6, [pc, #0x14]         @ 0xe350 <_start+0x1434>
    e338:      	add	r0, pc, r0
    e33c:      	add	r1, pc, r8
    e340:      	add	r3, pc, r6
    e344:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x1c84
    e348:      	andeq	r1, r1, r8, ror #11
    e34c:      	andeq	r1, r1, r12, ror #8
    e350:      	andeq	r1, r1, r8, asr r1
    e354:      	cmp	r0, #0
    e358:      	push	{r4, lr}
    e35c:      	beq	0xe378 <_start+0x145c>  @ imm = #0x14
    e360:      	sub	r4, r0, #4
    e364:      	add	r0, r0, #12
    e368:      	bl	0xc6d4 <wl_list_remove@plt> @ imm = #-0x1c9c
    e36c:      	mov	r0, r4
    e370:      	pop	{r4, lr}
    e374:      	b	0xc728 <free@plt>       @ imm = #-0x1c54
    e378:      	ldr	r0, [pc, #0x10]         @ 0xe390 <_start+0x1474>
    e37c:      	movw	r2, #0x542
    e380:      	ldr	r1, [pc, #0xc]          @ 0xe394 <_start+0x1478>
    e384:      	add	r0, pc, r0
    e388:      	add	r1, pc, r1
    e38c:      	bl	0x1ea54 <npe_abort>     @ imm = #0x106c0
    e390:      	strheq	r1, [r1], -r0
    e394:      	andeq	r1, r1, r0, lsr #8
    e398:      	ldr	r2, [pc, #0x30]         @ 0xe3d0 <_start+0x14b4>
    e39c:      	mov	r1, #240
    e3a0:      	push	{r3, r4, r5, lr}
    e3a4:      	add	r2, pc, r2
    e3a8:      	mov	r5, r0
    e3ac:      	mov	r3, #107
    e3b0:      	mov	r0, #1
    e3b4:      	bl	0x1eb6c <wcalloc_real>  @ imm = #0x107b0
    e3b8:      	subs	r4, r0, #0
    e3bc:      	beq	0xe3c8 <_start+0x14ac>  @ imm = #0x4
    e3c0:      	mov	r1, r5
    e3c4:      	bl	0x1bc78 <wlxs_surface_post_frame+0x2a0> @ imm = #0xd8ac
    e3c8:      	mov	r0, r4
    e3cc:      	pop	{r3, r4, r5, pc}
    e3d0:      	andeq	r1, r1, r4, lsl #8
    e3d4:      	push	{r4, r5, r6, lr}
    e3d8:      	mov	r4, r0
    e3dc:      	ldr	r0, [r1, #0x24]
    e3e0:      	mov	r6, r2
    e3e4:      	bl	0xe398 <_start+0x147c>  @ imm = #-0x54
    e3e8:      	ldr	r1, [pc, #0x5c]         @ 0xe44c <_start+0x1530>
    e3ec:      	add	r1, pc, r1
    e3f0:      	subs	r5, r0, #0
    e3f4:      	beq	0xe440 <_start+0x1524>  @ imm = #0x44
    e3f8:      	ldr	r12, [pc, #0x50]        @ 0xe450 <_start+0x1534>
    e3fc:      	mov	r3, r6
    e400:      	mov	r0, r4
    e404:      	mov	r2, #1
    e408:      	ldr	r1, [r1, r12]
    e40c:      	bl	0xc824 <wl_resource_create@plt> @ imm = #-0x1bf0
    e410:      	subs	r1, r0, #0
    e414:      	beq	0xe424 <_start+0x1508>  @ imm = #0x8
    e418:      	mov	r0, r5
    e41c:      	pop	{r4, r5, r6, lr}
    e420:      	b	0x1bd44 <wlxs_surface_post_frame+0x36c> @ imm = #0xd91c
    e424:      	mov	r0, r4
    e428:      	bl	0xc4f4 <wl_client_post_no_memory@plt> @ imm = #-0x1f3c
    e42c:      	mov	r0, r5
    e430:      	bl	0x1bd74 <wlxs_surface_post_frame+0x39c> @ imm = #0xd93c
    e434:      	mov	r0, r5
    e438:      	pop	{r4, r5, r6, lr}
    e43c:      	b	0xc728 <free@plt>       @ imm = #-0x1d1c
    e440:      	mov	r0, r4
    e444:      	pop	{r4, r5, r6, lr}
    e448:      	b	0xc4f4 <wl_client_post_no_memory@plt> @ imm = #-0x1f5c
    e44c:      	andeq	sp, r1, r8, lsr r6
    e450:      	andeq	r0, r0, r8, ror #4
    e454:      	push	{r4, r5, r6, lr}
    e458:      	subs	r5, r0, #0
    e45c:      	beq	0xe508 <_start+0x15ec>  @ imm = #0xa4
    e460:      	cmp	r1, #0
    e464:      	beq	0xe4e4 <_start+0x15c8>  @ imm = #0x78
    e468:      	ldr	r0, [r5, #0x10]
    e46c:      	bl	0xc86c <wl_list_insert@plt> @ imm = #-0x1c08
    e470:      	ldr	r0, [r5, #0xc]
    e474:      	cmp	r0, #0
    e478:      	beq	0xe4cc <_start+0x15b0>  @ imm = #0x4c
    e47c:      	add	r6, r5, #8
    e480:      	sub	r4, r0, #40
    e484:      	cmp	r6, r0
    e488:      	popeq	{r4, r5, r6, pc}
    e48c:      	mov	r1, r4
    e490:      	mov	r0, r5
    e494:      	bl	0xdcd0 <_start+0xdb4>   @ imm = #-0x7cc
    e498:      	ldr	r1, [r4, #0x2c]
    e49c:      	cmp	r1, #0
    e4a0:      	beq	0xe4b4 <_start+0x1598>  @ imm = #0xc
    e4a4:      	cmp	r6, r1
    e4a8:      	sub	r4, r1, #40
    e4ac:      	bne	0xe48c <_start+0x1570>  @ imm = #-0x28
    e4b0:      	pop	{r4, r5, r6, pc}
    e4b4:      	ldr	r2, [pc, #0x70]         @ 0xe52c <_start+0x1610>
    e4b8:      	ldr	r4, [pc, #0x70]         @ 0xe530 <_start+0x1614>
    e4bc:      	add	r0, pc, r2
    e4c0:      	mov	r2, #162
    e4c4:      	add	r1, pc, r4
    e4c8:      	bl	0x1ea54 <npe_abort>     @ imm = #0x10584
    e4cc:      	ldr	r5, [pc, #0x60]         @ 0xe534 <_start+0x1618>
    e4d0:      	mov	r2, #162
    e4d4:      	ldr	r6, [pc, #0x5c]         @ 0xe538 <_start+0x161c>
    e4d8:      	add	r0, pc, r5
    e4dc:      	add	r1, pc, r6
    e4e0:      	bl	0x1ea54 <npe_abort>     @ imm = #0x1056c
    e4e4:      	ldr	r12, [pc, #0x50]        @ 0xe53c <_start+0x1620>
    e4e8:      	mov	r2, #156
    e4ec:      	ldr	r3, [pc, #0x4c]         @ 0xe540 <_start+0x1624>
    e4f0:      	ldr	r1, [pc, #0x4c]         @ 0xe544 <_start+0x1628>
    e4f4:      	add	lr, pc, r12
    e4f8:      	add	r0, pc, r3
    e4fc:      	add	r3, lr, #20
    e500:      	add	r1, pc, r1
    e504:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x1e44
    e508:      	ldr	r0, [pc, #0x38]         @ 0xe548 <_start+0x162c>
    e50c:      	mov	r2, #155
    e510:      	ldr	r5, [pc, #0x34]         @ 0xe54c <_start+0x1630>
    e514:      	ldr	r6, [pc, #0x34]         @ 0xe550 <_start+0x1634>
    e518:      	add	r4, pc, r0
    e51c:      	add	r3, r4, #20
    e520:      	add	r0, pc, r5
    e524:      	add	r1, pc, r6
    e528:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x1e68
    e52c:      	andeq	r1, r1, r8, lsr #9
    e530:      	andeq	r1, r1, r4, ror #5
    e534:      	andeq	r1, r1, r8, ror #8
    e538:      	andeq	r1, r1, r12, asr #5
    e53c:      	andeq	r0, r1, r4, lsr #31
    e540:      	andeq	r2, r1, r12, lsr #29
    e544:      	andeq	r1, r1, r8, lsr #5
    e548:      	andeq	r0, r1, r0, lsl #31
    e54c:      	strdeq	r4, r5, [r1], -r12
    e550:      	andeq	r1, r1, r4, lsl #5
    e554:      	push	{r4, lr}
    e558:      	mov	r4, r0
    e55c:      	add	r0, r0, #16
    e560:      	bl	0xc92c <wl_list_empty@plt> @ imm = #-0x1c3c
    e564:      	cmp	r0, #0
    e568:      	bne	0xe590 <_start+0x1674>  @ imm = #0x20
    e56c:      	ldr	r0, [r4, #0x14]
    e570:      	cmp	r0, #0
    e574:      	popne	{r4, pc}
    e578:      	ldr	r0, [pc, #0x18]         @ 0xe598 <_start+0x167c>
    e57c:      	mov	r2, #176
    e580:      	ldr	r1, [pc, #0x14]         @ 0xe59c <_start+0x1680>
    e584:      	add	r0, pc, r0
    e588:      	add	r1, pc, r1
    e58c:      	bl	0x1ea54 <npe_abort>     @ imm = #0x104c0
    e590:      	mov	r0, #0
    e594:      	pop	{r4, pc}
    e598:      	strdeq	r1, r2, [r1], -r4
    e59c:      	andeq	r1, r1, r0, lsr #4

0000e5a0 <wlxs_compositor_get_output>:
    e5a0:      	cmp	r0, #0
    e5a4:      	push	{r3, lr}
    e5a8:      	beq	0xe620 <wlxs_compositor_get_output+0x80> @ imm = #0x70
    e5ac:      	ldr	r3, [r0, #0x14]
    e5b0:      	cmp	r3, #0
    e5b4:      	addne	r0, r0, #16
    e5b8:      	bne	0xe5d8 <wlxs_compositor_get_output+0x38> @ imm = #0x18
    e5bc:      	b	0xe608 <wlxs_compositor_get_output+0x68> @ imm = #0x44
    e5c0:      	ldr	r2, [r3, #0x28]
    e5c4:      	cmp	r2, r1
    e5c8:      	beq	0xe5e8 <wlxs_compositor_get_output+0x48> @ imm = #0x18
    e5cc:      	ldr	r3, [r3, #0x4]
    e5d0:      	cmp	r3, #0
    e5d4:      	beq	0xe5f0 <wlxs_compositor_get_output+0x50> @ imm = #0x14
    e5d8:      	cmp	r0, r3
    e5dc:      	bne	0xe5c0 <wlxs_compositor_get_output+0x20> @ imm = #-0x24
    e5e0:      	mov	r0, #0
    e5e4:      	pop	{r3, pc}
    e5e8:      	mov	r0, r3
    e5ec:      	pop	{r3, pc}
    e5f0:      	ldr	r0, [pc, #0x4c]         @ 0xe644 <wlxs_compositor_get_output+0xa4>
    e5f4:      	mov	r2, #185
    e5f8:      	ldr	r1, [pc, #0x48]         @ 0xe648 <wlxs_compositor_get_output+0xa8>
    e5fc:      	add	r0, pc, r0
    e600:      	add	r1, pc, r1
    e604:      	bl	0x1ea54 <npe_abort>     @ imm = #0x10448
    e608:      	ldr	r12, [pc, #0x3c]        @ 0xe64c <wlxs_compositor_get_output+0xac>
    e60c:      	mov	r2, #185
    e610:      	ldr	lr, [pc, #0x38]         @ 0xe650 <wlxs_compositor_get_output+0xb0>
    e614:      	add	r0, pc, r12
    e618:      	add	r1, pc, lr
    e61c:      	bl	0x1ea54 <npe_abort>     @ imm = #0x10430
    e620:      	ldr	r2, [pc, #0x2c]         @ 0xe654 <wlxs_compositor_get_output+0xb4>
    e624:      	ldr	r0, [pc, #0x2c]         @ 0xe658 <wlxs_compositor_get_output+0xb8>
    e628:      	ldr	r1, [pc, #0x2c]         @ 0xe65c <wlxs_compositor_get_output+0xbc>
    e62c:      	add	r3, pc, r2
    e630:      	add	r0, pc, r0
    e634:      	mov	r2, #182
    e638:      	add	r3, r3, #44
    e63c:      	add	r1, pc, r1
    e640:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x1f80
    e644:      	strheq	r1, [r1], -r12
    e648:      	andeq	r1, r1, r8, lsr #3
    e64c:      	andeq	r1, r1, r4, ror r1
    e650:      	muleq	r1, r0, r1
    e654:      	andeq	r0, r1, r12, ror #28
    e658:      	andeq	r4, r1, r12, ror #7
    e65c:      	andeq	r1, r1, r12, ror #2

0000e660 <wlxs_compositor_set_default_keymap>:
    e660:      	push	{r4, r5, r6, lr}
    e664:      	subs	r5, r0, #0
    e668:      	mov	r6, r1
    e66c:      	beq	0xe738 <wlxs_compositor_set_default_keymap+0xd8> @ imm = #0xc4
    e670:      	cmp	r1, #0
    e674:      	beq	0xe714 <wlxs_compositor_set_default_keymap+0xb4> @ imm = #0x98
    e678:      	add	r0, r5, #160
    e67c:      	bl	0x13810 <wlxs_load_image+0xea8> @ imm = #0x518c
    e680:      	ldr	r3, [r5, #0xa0]
    e684:      	cmp	r3, #0
    e688:      	popeq	{r4, r5, r6, pc}
    e68c:      	ldr	r0, [r5, #0xc]
    e690:      	cmp	r0, #0
    e694:      	beq	0xe6fc <wlxs_compositor_set_default_keymap+0x9c> @ imm = #0x60
    e698:      	add	r5, r5, #8
    e69c:      	sub	r4, r0, #40
    e6a0:      	cmp	r5, r0
    e6a4:      	bne	0xe6c4 <wlxs_compositor_set_default_keymap+0x64> @ imm = #0x18
    e6a8:      	pop	{r4, r5, r6, pc}
    e6ac:      	ldr	r2, [r4, #0x2c]
    e6b0:      	cmp	r2, #0
    e6b4:      	beq	0xe6e4 <wlxs_compositor_set_default_keymap+0x84> @ imm = #0x28
    e6b8:      	cmp	r5, r2
    e6bc:      	sub	r4, r2, #40
    e6c0:      	beq	0xe6e0 <wlxs_compositor_set_default_keymap+0x80> @ imm = #0x18
    e6c4:      	ldr	r1, [r4, #0x40]
    e6c8:      	cmp	r1, #0
    e6cc:      	bne	0xe6ac <wlxs_compositor_set_default_keymap+0x4c> @ imm = #-0x28
    e6d0:      	mov	r0, r4
    e6d4:      	mov	r1, r6
    e6d8:      	bl	0x1383c <wlxs_input_group_set_keymap> @ imm = #0x515c
    e6dc:      	b	0xe6ac <wlxs_compositor_set_default_keymap+0x4c> @ imm = #-0x38
    e6e0:      	pop	{r4, r5, r6, pc}
    e6e4:      	ldr	r4, [pc, #0x70]         @ 0xe75c <wlxs_compositor_set_default_keymap+0xfc>
    e6e8:      	mov	r2, #207
    e6ec:      	ldr	r5, [pc, #0x6c]         @ 0xe760 <wlxs_compositor_set_default_keymap+0x100>
    e6f0:      	add	r0, pc, r4
    e6f4:      	add	r1, pc, r5
    e6f8:      	bl	0x1ea54 <npe_abort>     @ imm = #0x10354
    e6fc:      	ldr	r6, [pc, #0x60]         @ 0xe764 <wlxs_compositor_set_default_keymap+0x104>
    e700:      	mov	r2, #207
    e704:      	ldr	r12, [pc, #0x5c]        @ 0xe768 <wlxs_compositor_set_default_keymap+0x108>
    e708:      	add	r0, pc, r6
    e70c:      	add	r1, pc, r12
    e710:      	bl	0x1ea54 <npe_abort>     @ imm = #0x1033c
    e714:      	ldr	lr, [pc, #0x50]         @ 0xe76c <wlxs_compositor_set_default_keymap+0x10c>
    e718:      	mov	r2, #199
    e71c:      	ldr	r0, [pc, #0x4c]         @ 0xe770 <wlxs_compositor_set_default_keymap+0x110>
    e720:      	ldr	r1, [pc, #0x4c]         @ 0xe774 <wlxs_compositor_set_default_keymap+0x114>
    e724:      	add	r3, pc, lr
    e728:      	add	r0, pc, r0
    e72c:      	add	r3, r3, #72
    e730:      	add	r1, pc, r1
    e734:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x2074
    e738:      	ldr	r2, [pc, #0x38]         @ 0xe778 <wlxs_compositor_set_default_keymap+0x118>
    e73c:      	ldr	r5, [pc, #0x38]         @ 0xe77c <wlxs_compositor_set_default_keymap+0x11c>
    e740:      	ldr	r6, [pc, #0x38]         @ 0xe780 <wlxs_compositor_set_default_keymap+0x120>
    e744:      	add	r4, pc, r2
    e748:      	add	r0, pc, r5
    e74c:      	mov	r2, #198
    e750:      	add	r3, r4, #72
    e754:      	add	r1, pc, r6
    e758:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x2098
    e75c:      	andeq	r1, r1, r4, ror r2
    e760:      	strheq	r1, [r1], -r4
    e764:      	andeq	r1, r1, r8, lsr r2
    e768:      	muleq	r1, r12, r0
    e76c:      	andeq	r0, r1, r4, ror sp
    e770:      	andeq	r1, r1, r12, ror #4
    e774:      	andeq	r1, r1, r8, ror r0
    e778:      	andeq	r0, r1, r4, asr sp
    e77c:      	ldrdeq	r4, r5, [r1], -r4
    e780:      	andeq	r1, r1, r4, asr r0

0000e784 <wlxs_compositor_get_input_group>:
    e784:      	push	{r4, r5, r6, r7, r8, lr}
    e788:      	subs	r7, r0, #0
    e78c:      	ldr	r8, [pc, #0x1f4]        @ 0xe988 <wlxs_compositor_get_input_group+0x204>
    e790:      	sub	sp, sp, #8
    e794:      	mov	r5, r1
    e798:      	add	r8, pc, r8
    e79c:      	beq	0xe928 <wlxs_compositor_get_input_group+0x1a4> @ imm = #0x184
    e7a0:      	ldr	r3, [r7, #0xc]
    e7a4:      	cmp	r3, #0
    e7a8:      	beq	0xe910 <wlxs_compositor_get_input_group+0x18c> @ imm = #0x160
    e7ac:      	add	r6, r7, #8
    e7b0:      	sub	r4, r3, #40
    e7b4:      	cmp	r6, r3
    e7b8:      	beq	0xe800 <wlxs_compositor_get_input_group+0x7c> @ imm = #0x40
    e7bc:      	cmp	r1, #0
    e7c0:      	bne	0xe7e0 <wlxs_compositor_get_input_group+0x5c> @ imm = #0x18
    e7c4:      	b	0xe7f4 <wlxs_compositor_get_input_group+0x70> @ imm = #0x28
    e7c8:      	ldr	r0, [r4, #0x2c]
    e7cc:      	cmp	r0, #0
    e7d0:      	beq	0xe8f8 <wlxs_compositor_get_input_group+0x174> @ imm = #0x120
    e7d4:      	cmp	r6, r0
    e7d8:      	sub	r4, r0, #40
    e7dc:      	beq	0xe80c <wlxs_compositor_get_input_group+0x88> @ imm = #0x28
    e7e0:      	mov	r0, r5
    e7e4:      	ldr	r1, [r4, #0x4]
    e7e8:      	bl	0xcaf4 <strcmp@plt>     @ imm = #-0x1cfc
    e7ec:      	cmp	r0, #0
    e7f0:      	bne	0xe7c8 <wlxs_compositor_get_input_group+0x44> @ imm = #-0x30
    e7f4:      	mov	r0, r4
    e7f8:      	add	sp, sp, #8
    e7fc:      	pop	{r4, r5, r6, r7, r8, pc}
    e800:      	cmp	r1, #0
    e804:      	ldreq	r5, [pc, #0x180]        @ 0xe98c <wlxs_compositor_get_input_group+0x208>
    e808:      	addeq	r5, pc, r5
    e80c:      	ldr	r2, [pc, #0x17c]        @ 0xe990 <wlxs_compositor_get_input_group+0x20c>
    e810:      	mov	r3, #220
    e814:      	mov	r1, #84
    e818:      	mov	r0, #1
    e81c:      	add	r2, pc, r2
    e820:      	bl	0x1eb6c <wcalloc_real>  @ imm = #0x10344
    e824:      	ldr	r1, [pc, #0x168]        @ 0xe994 <wlxs_compositor_get_input_group+0x210>
    e828:      	mov	r2, r5
    e82c:      	add	r1, pc, r1
    e830:      	mov	r4, r0
    e834:      	mov	r0, #2
    e838:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0x10060
    e83c:      	mov	r2, r5
    e840:      	mov	r0, r4
    e844:      	mov	r1, r7
    e848:      	bl	0x138d8 <wlxs_input_group_init> @ imm = #0x5088
    e84c:      	add	r1, r4, #40
    e850:      	ldr	r0, [r7, #0x8]
    e854:      	bl	0xc86c <wl_list_insert@plt> @ imm = #-0x1ff0
    e858:      	ldr	r12, [pc, #0x138]       @ 0xe998 <wlxs_compositor_get_input_group+0x214>
    e85c:      	ldr	r1, [pc, #0x138]        @ 0xe99c <wlxs_compositor_get_input_group+0x218>
    e860:      	mov	r3, r4
    e864:      	ldr	r0, [r7]
    e868:      	mov	r2, #3
    e86c:      	ldr	r1, [r8, r1]
    e870:      	ldr	r8, [r8, r12]
    e874:      	str	r8, [sp]
    e878:      	bl	0xc89c <wl_global_create@plt> @ imm = #-0x1fe4
    e87c:      	mov	r1, r4
    e880:      	str	r0, [r4]
    e884:      	mov	r0, r7
    e888:      	bl	0xdcd0 <_start+0xdb4>   @ imm = #-0xbc0
    e88c:      	ldr	r1, [r7, #0xa0]
    e890:      	cmp	r1, #0
    e894:      	beq	0xe8a0 <wlxs_compositor_get_input_group+0x11c> @ imm = #0x4
    e898:      	mov	r0, r4
    e89c:      	bl	0x1383c <wlxs_input_group_set_keymap> @ imm = #0x4f98
    e8a0:      	mov	r0, r6
    e8a4:      	bl	0xc92c <wl_list_empty@plt> @ imm = #-0x1f80
    e8a8:      	cmp	r0, #0
    e8ac:      	bne	0xe94c <wlxs_compositor_get_input_group+0x1c8> @ imm = #0x98
    e8b0:      	ldr	lr, [r7, #0x8]
    e8b4:      	cmp	lr, #0
    e8b8:      	beq	0xe970 <wlxs_compositor_get_input_group+0x1ec> @ imm = #0xb0
    e8bc:      	mov	r1, r5
    e8c0:      	ldr	r0, [lr, #-0x24]
    e8c4:      	sub	r4, lr, #40
    e8c8:      	bl	0xcaf4 <strcmp@plt>     @ imm = #-0x1ddc
    e8cc:      	cmp	r0, #0
    e8d0:      	beq	0xe7f4 <wlxs_compositor_get_input_group+0x70> @ imm = #-0xe4
    e8d4:      	ldr	r7, [pc, #0xc4]         @ 0xe9a0 <wlxs_compositor_get_input_group+0x21c>
    e8d8:      	mov	r2, #256
    e8dc:      	ldr	r6, [pc, #0xc0]         @ 0xe9a4 <wlxs_compositor_get_input_group+0x220>
    e8e0:      	ldr	r5, [pc, #0xc0]         @ 0xe9a8 <wlxs_compositor_get_input_group+0x224>
    e8e4:      	add	r3, pc, r7
    e8e8:      	add	r0, pc, r6
    e8ec:      	add	r3, r3, #108
    e8f0:      	add	r1, pc, r5
    e8f4:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x2234
    e8f8:      	ldr	r4, [pc, #0xac]         @ 0xe9ac <wlxs_compositor_get_input_group+0x228>
    e8fc:      	mov	r2, #244
    e900:      	ldr	r7, [pc, #0xa8]         @ 0xe9b0 <wlxs_compositor_get_input_group+0x22c>
    e904:      	add	r0, pc, r4
    e908:      	add	r1, pc, r7
    e90c:      	bl	0x1ea54 <npe_abort>     @ imm = #0x10140
    e910:      	ldr	r3, [pc, #0x9c]         @ 0xe9b4 <wlxs_compositor_get_input_group+0x230>
    e914:      	mov	r2, #244
    e918:      	ldr	r6, [pc, #0x98]         @ 0xe9b8 <wlxs_compositor_get_input_group+0x234>
    e91c:      	add	r0, pc, r3
    e920:      	add	r1, pc, r6
    e924:      	bl	0x1ea54 <npe_abort>     @ imm = #0x10128
    e928:      	ldr	r5, [pc, #0x8c]         @ 0xe9bc <wlxs_compositor_get_input_group+0x238>
    e92c:      	mov	r2, #241
    e930:      	ldr	r0, [pc, #0x88]         @ 0xe9c0 <wlxs_compositor_get_input_group+0x23c>
    e934:      	ldr	r12, [pc, #0x88]        @ 0xe9c4 <wlxs_compositor_get_input_group+0x240>
    e938:      	add	r1, pc, r5
    e93c:      	add	r3, r1, #108
    e940:      	add	r0, pc, r0
    e944:      	add	r1, pc, r12
    e948:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x2288
    e94c:      	ldr	r2, [pc, #0x74]         @ 0xe9c8 <wlxs_compositor_get_input_group+0x244>
    e950:      	ldr	r8, [pc, #0x74]         @ 0xe9cc <wlxs_compositor_get_input_group+0x248>
    e954:      	ldr	lr, [pc, #0x74]         @ 0xe9d0 <wlxs_compositor_get_input_group+0x24c>
    e958:      	add	r12, pc, r2
    e95c:      	add	r0, pc, r8
    e960:      	mov	r2, #253
    e964:      	add	r3, r12, #108
    e968:      	add	r1, pc, lr
    e96c:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x22ac
    e970:      	ldr	r0, [pc, #0x5c]         @ 0xe9d4 <wlxs_compositor_get_input_group+0x250>
    e974:      	mov	r2, #255
    e978:      	ldr	r1, [pc, #0x58]         @ 0xe9d8 <wlxs_compositor_get_input_group+0x254>
    e97c:      	add	r0, pc, r0
    e980:      	add	r1, pc, r1
    e984:      	bl	0x1ea54 <npe_abort>     @ imm = #0x100c8
    e988:      	andeq	sp, r1, r12, lsl #5
    e98c:      	andeq	r0, r1, r12, ror r11
    e990:      	andeq	r0, r1, r12, lsl #31
    e994:      	andeq	r1, r1, r0, ror r1
    e998:      	andeq	r0, r0, r8, asr r2
    e99c:      	andeq	r0, r0, r12, ror #4
    e9a0:      	strheq	r0, [r1], -r4
    e9a4:      	andeq	r1, r1, r8, lsl r1
    e9a8:      	strheq	r0, [r1], -r8
    e9ac:      	andeq	r1, r1, r0, rrx
    e9b0:      	andeq	r0, r1, r0, lsr #29
    e9b4:      	andeq	r1, r1, r4, lsr #32
    e9b8:      	andeq	r0, r1, r8, lsl #29
    e9bc:      	andeq	r0, r1, r0, ror #22
    e9c0:      	ldrdeq	r4, r5, [r1], -r12
    e9c4:      	andeq	r0, r1, r4, ror #28
    e9c8:      	andeq	r0, r1, r0, asr #22
    e9cc:      	andeq	r1, r1, r8, asr r0
    e9d0:      	andeq	r0, r1, r0, asr #28
    e9d4:      	andeq	r1, r1, r4, rrx
    e9d8:      	andeq	r0, r1, r8, lsr #28

0000e9dc <wlxs_compositor_remove_input_device>:
    e9dc:      	cmp	r0, #0
    e9e0:      	push	{r3, r4, r5, r6, r7, lr}
    e9e4:      	mov	r4, r2
    e9e8:      	mov	r5, r3
    e9ec:      	beq	0xea7c <wlxs_compositor_remove_input_device+0xa0> @ imm = #0x88
    e9f0:      	ldr	r3, [r0, #0xc]
    e9f4:      	cmp	r3, #0
    e9f8:      	beq	0xea64 <wlxs_compositor_remove_input_device+0x88> @ imm = #0x64
    e9fc:      	add	r7, r0, #8
    ea00:      	sub	r6, r3, #40
    ea04:      	cmp	r7, r3
    ea08:      	bne	0xea28 <wlxs_compositor_remove_input_device+0x4c> @ imm = #0x18
    ea0c:      	pop	{r3, r4, r5, r6, r7, pc}
    ea10:      	ldr	r0, [r6, #0x2c]
    ea14:      	cmp	r0, #0
    ea18:      	beq	0xea4c <wlxs_compositor_remove_input_device+0x70> @ imm = #0x2c
    ea1c:      	cmp	r7, r0
    ea20:      	sub	r6, r0, #40
    ea24:      	beq	0xea48 <wlxs_compositor_remove_input_device+0x6c> @ imm = #0x1c
    ea28:      	mov	r0, r6
    ea2c:      	mov	r2, r4
    ea30:      	mov	r3, r5
    ea34:      	bl	0x139d0 <wlxs_input_group_find> @ imm = #0x4f94
    ea38:      	cmp	r0, #0
    ea3c:      	beq	0xea10 <wlxs_compositor_remove_input_device+0x34> @ imm = #-0x34
    ea40:      	pop	{r3, r4, r5, r6, r7, lr}
    ea44:      	b	0x13c98 <wlxs_input_device_destroy> @ imm = #0x524c
    ea48:      	pop	{r3, r4, r5, r6, r7, pc}
    ea4c:      	ldr	r1, [pc, #0x4c]         @ 0xeaa0 <wlxs_compositor_remove_input_device+0xc4>
    ea50:      	mov	r2, #123
    ea54:      	ldr	r4, [pc, #0x48]         @ 0xeaa4 <wlxs_compositor_remove_input_device+0xc8>
    ea58:      	add	r0, pc, r1
    ea5c:      	add	r1, pc, r4
    ea60:      	bl	0x1ea54 <npe_abort>     @ imm = #0xffec
    ea64:      	ldr	r2, [pc, #0x3c]         @ 0xeaa8 <wlxs_compositor_remove_input_device+0xcc>
    ea68:      	ldr	r5, [pc, #0x3c]         @ 0xeaac <wlxs_compositor_remove_input_device+0xd0>
    ea6c:      	add	r0, pc, r2
    ea70:      	mov	r2, #123
    ea74:      	add	r1, pc, r5
    ea78:      	bl	0x1ea54 <npe_abort>     @ imm = #0xffd4
    ea7c:      	ldr	r6, [pc, #0x2c]         @ 0xeab0 <wlxs_compositor_remove_input_device+0xd4>
    ea80:      	mov	r2, #264
    ea84:      	ldr	r12, [pc, #0x28]        @ 0xeab4 <wlxs_compositor_remove_input_device+0xd8>
    ea88:      	ldr	lr, [pc, #0x28]         @ 0xeab8 <wlxs_compositor_remove_input_device+0xdc>
    ea8c:      	add	r7, pc, r6
    ea90:      	add	r0, pc, r12
    ea94:      	add	r3, r7, #140
    ea98:      	add	r1, pc, lr
    ea9c:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x23dc
    eaa0:      	andeq	r0, r1, r12, lsl #30
    eaa4:      	andeq	r0, r1, r12, asr #26
    eaa8:      	ldrdeq	r0, r1, [r1], -r4
    eaac:      	andeq	r0, r1, r4, lsr sp
    eab0:      	andeq	r0, r1, r12, lsl #20
    eab4:      	andeq	r3, r1, r12, lsl #31
    eab8:      	andeq	r0, r1, r0, lsl sp

0000eabc <wlxs_compositor_add_ev_device>:
    eabc:      	push	{r4, r5, r6, lr}
    eac0:      	subs	r6, r0, #0
    eac4:      	mov	r4, r2
    eac8:      	mov	r5, r1
    eacc:      	beq	0xeb00 <wlxs_compositor_add_ev_device+0x44> @ imm = #0x2c
    ead0:      	cmp	r1, #0
    ead4:      	beq	0xeb48 <wlxs_compositor_add_ev_device+0x8c> @ imm = #0x6c
    ead8:      	cmp	r2, #0
    eadc:      	beq	0xeb24 <wlxs_compositor_add_ev_device+0x68> @ imm = #0x40
    eae0:      	ldr	r0, [r6, #0x44]
    eae4:      	bl	0x1e200 <ht_get>        @ imm = #0xf714
    eae8:      	mov	r1, r5
    eaec:      	mov	r2, r4
    eaf0:      	mov	r3, r0
    eaf4:      	ldr	r0, [r6]
    eaf8:      	pop	{r4, r5, r6, lr}
    eafc:      	b	0x12868 <wlxs_config_has_any+0x10d0> @ imm = #0x3d64
    eb00:      	ldr	r5, [pc, #0x64]         @ 0xeb6c <wlxs_compositor_add_ev_device+0xb0>
    eb04:      	mov	r2, #276
    eb08:      	ldr	r1, [pc, #0x60]         @ 0xeb70 <wlxs_compositor_add_ev_device+0xb4>
    eb0c:      	ldr	r12, [pc, #0x60]        @ 0xeb74 <wlxs_compositor_add_ev_device+0xb8>
    eb10:      	add	r3, pc, r5
    eb14:      	add	r0, pc, r1
    eb18:      	add	r3, r3, #176
    eb1c:      	add	r1, pc, r12
    eb20:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x2460
    eb24:      	ldr	r3, [pc, #0x4c]         @ 0xeb78 <wlxs_compositor_add_ev_device+0xbc>
    eb28:      	movw	r2, #0x116
    eb2c:      	ldr	r0, [pc, #0x48]         @ 0xeb7c <wlxs_compositor_add_ev_device+0xc0>
    eb30:      	ldr	r12, [pc, #0x48]        @ 0xeb80 <wlxs_compositor_add_ev_device+0xc4>
    eb34:      	add	r1, pc, r3
    eb38:      	add	r3, r1, #176
    eb3c:      	add	r0, pc, r0
    eb40:      	add	r1, pc, r12
    eb44:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x2484
    eb48:      	ldr	r2, [pc, #0x34]         @ 0xeb84 <wlxs_compositor_add_ev_device+0xc8>
    eb4c:      	ldr	r6, [pc, #0x34]         @ 0xeb88 <wlxs_compositor_add_ev_device+0xcc>
    eb50:      	ldr	r4, [pc, #0x34]         @ 0xeb8c <wlxs_compositor_add_ev_device+0xd0>
    eb54:      	add	lr, pc, r2
    eb58:      	add	r0, pc, r6
    eb5c:      	movw	r2, #0x115
    eb60:      	add	r3, lr, #176
    eb64:      	add	r1, pc, r4
    eb68:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x24a8
    eb6c:      	andeq	r0, r1, r8, lsl #19
    eb70:      	andeq	r3, r1, r8, lsl #30
    eb74:      	andeq	r0, r1, r12, lsl #25
    eb78:      	andeq	r0, r1, r4, ror #18
    eb7c:      	andeq	r1, r1, r12, ror #14
    eb80:      	andeq	r0, r1, r8, ror #24
    eb84:      	andeq	r0, r1, r4, asr #18
    eb88:      	andeq	r1, r1, r4, asr #14
    eb8c:      	andeq	r0, r1, r4, asr #24
    eb90:      	push	{r4, r5, r6, r7, lr}
    eb94:      	sub	sp, sp, #12
    eb98:      	add	r12, sp, #8
    eb9c:      	mov	r5, r1
    eba0:      	mov	r4, r0
    eba4:      	mov	r0, r1
    eba8:      	ldr	r1, [pc, #0x68]         @ 0xec18 <wlxs_compositor_add_ev_device+0x15c>
    ebac:      	mov	r6, #0
    ebb0:      	mov	r7, r2
    ebb4:      	str	r6, [r12, #-0x4]!
    ebb8:      	add	r1, pc, r1
    ebbc:      	mov	r2, r12
    ebc0:      	bl	0xc7dc <sscanf@plt>     @ imm = #-0x23ec
    ebc4:      	cmp	r0, r6
    ebc8:      	ble	0xebf8 <wlxs_compositor_add_ev_device+0x13c> @ imm = #0x28
    ebcc:      	ldr	r1, [sp, #0x4]
    ebd0:      	mov	r0, r4
    ebd4:      	bl	0xe784 <wlxs_compositor_get_input_group> @ imm = #-0x458
    ebd8:      	mov	r1, r7
    ebdc:      	mov	r2, r0
    ebe0:      	mov	r0, r4
    ebe4:      	bl	0xeabc <wlxs_compositor_add_ev_device> @ imm = #-0x130
    ebe8:      	ldr	r0, [sp, #0x4]
    ebec:      	bl	0xc728 <free@plt>       @ imm = #-0x24cc
    ebf0:      	add	sp, sp, #12
    ebf4:      	pop	{r4, r5, r6, r7, pc}
    ebf8:      	ldr	lr, [pc, #0x1c]         @ 0xec1c <wlxs_compositor_add_ev_device+0x160>
    ebfc:      	mov	r0, r6
    ec00:      	mov	r2, r5
    ec04:      	mov	r3, r7
    ec08:      	add	r1, pc, lr
    ec0c:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0xfc8c
    ec10:      	add	sp, sp, #12
    ec14:      	pop	{r4, r5, r6, r7, pc}
    ec18:      	strdeq	r1, r2, [r1], -r8
    ec1c:      	strheq	r1, [r1], -r8

0000ec20 <wlxs_compositor_ignore_ev_device>:
    ec20:      	push	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
    ec24:      	subs	r11, r0, #0
    ec28:      	sub	sp, sp, #12
    ec2c:      	mov	r8, r1
    ec30:      	beq	0xed10 <wlxs_compositor_ignore_ev_device+0xf0> @ imm = #0xd8
    ec34:      	cmp	r1, #0
    ec38:      	beq	0xed34 <wlxs_compositor_ignore_ev_device+0x114> @ imm = #0xf4
    ec3c:      	mov	r0, r1
    ec40:      	bl	0xc7d0 <strlen@plt>     @ imm = #-0x2478
    ec44:      	ldr	r1, [pc, #0x10c]        @ 0xed58 <wlxs_compositor_ignore_ev_device+0x138>
    ec48:      	movw	r2, #0x125
    ec4c:      	add	r1, pc, r1
    ec50:      	mov	r10, r0
    ec54:      	add	r0, r0, #25
    ec58:      	bl	0x1eb90 <wmalloc_real>  @ imm = #0xff30
    ec5c:      	mov	r9, r0
    ec60:      	mov	r0, r8
    ec64:      	add	r1, r9, #8
    ec68:      	bl	0xe29c <_start+0x1380>  @ imm = #-0x9d4
    ec6c:      	cmn	r0, #1
    ec70:      	beq	0xece8 <wlxs_compositor_ignore_ev_device+0xc8> @ imm = #0x70
    ec74:      	ldrd	r4, r5, [r9, #8]
    ec78:      	bic	r0, r5, #4080
    ec7c:      	lsr	r6, r4, #8
    ec80:      	lsr	r2, r4, #12
    ec84:      	orr	r7, r6, r5, lsl #24
    ec88:      	orr	r5, r2, r5, lsl #20
    ec8c:      	bic	r3, r0, #15
    ec90:      	ubfx	r12, r7, #0x0, #0xc
    ec94:      	bic	lr, r5, #255
    ec98:      	uxtb	r4, r4
    ec9c:      	orr	r3, r3, r12
    eca0:      	orr	r0, lr, r4
    eca4:      	ldr	r6, [pc, #0xb0]         @ 0xed5c <wlxs_compositor_ignore_ev_device+0x13c>
    eca8:      	add	r7, r9, #24
    ecac:      	str	r0, [sp]
    ecb0:      	mov	r2, r8
    ecb4:      	add	r1, pc, r6
    ecb8:      	mov	r0, #2
    ecbc:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0xfbdc
    ecc0:      	mov	r1, r8
    ecc4:      	add	r2, r10, #1
    ecc8:      	mov	r0, r7
    eccc:      	str	r7, [r9, #0x10]
    ecd0:      	bl	0xc7f4 <memcpy@plt>     @ imm = #-0x24e4
    ecd4:      	ldr	r0, [r11, #0x18]
    ecd8:      	mov	r1, r9
    ecdc:      	add	sp, sp, #12
    ece0:      	pop	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
    ece4:      	b	0xc86c <wl_list_insert@plt> @ imm = #-0x2480
    ece8:      	ldr	r1, [pc, #0x70]         @ 0xed60 <wlxs_compositor_ignore_ev_device+0x140>
    ecec:      	mov	r0, #0
    ecf0:      	mov	r2, r8
    ecf4:      	add	r1, pc, r1
    ecf8:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0xfba0
    ecfc:      	mov	r0, #0
    ed00:      	vmov.i32	d16, #0x0
    ed04:      	mov	r3, r0
    ed08:      	vstr	d16, [r9, #8]
    ed0c:      	b	0xeca4 <wlxs_compositor_ignore_ev_device+0x84> @ imm = #-0x70
    ed10:      	ldr	r2, [pc, #0x4c]         @ 0xed64 <wlxs_compositor_ignore_ev_device+0x144>
    ed14:      	ldr	r3, [pc, #0x4c]         @ 0xed68 <wlxs_compositor_ignore_ev_device+0x148>
    ed18:      	ldr	r12, [pc, #0x4c]        @ 0xed6c <wlxs_compositor_ignore_ev_device+0x14c>
    ed1c:      	add	r5, pc, r2
    ed20:      	add	r0, pc, r3
    ed24:      	movw	r2, #0x121
    ed28:      	add	r3, r5, #208
    ed2c:      	add	r1, pc, r12
    ed30:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x2670
    ed34:      	ldr	r11, [pc, #0x34]        @ 0xed70 <wlxs_compositor_ignore_ev_device+0x150>
    ed38:      	movw	r2, #0x122
    ed3c:      	ldr	r10, [pc, #0x30]        @ 0xed74 <wlxs_compositor_ignore_ev_device+0x154>
    ed40:      	ldr	r9, [pc, #0x30]         @ 0xed78 <wlxs_compositor_ignore_ev_device+0x158>
    ed44:      	add	r8, pc, r11
    ed48:      	add	r0, pc, r10
    ed4c:      	add	r3, r8, #208
    ed50:      	add	r1, pc, r9
    ed54:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x2694
    ed58:      	andeq	r0, r1, r12, asr r11
    ed5c:      	andeq	r1, r1, r0, ror r6
    ed60:      	strdeq	r1, r2, [r1], -r4
    ed64:      	andeq	r0, r1, r12, ror r7
    ed68:      	strdeq	r3, r4, [r1], -r12
    ed6c:      	andeq	r0, r1, r12, ror r10
    ed70:      	andeq	r0, r1, r4, asr r7
    ed74:      	muleq	r1, r8, r5
    ed78:      	andeq	r0, r1, r8, asr r10

0000ed7c <wlxs_compositor_is_ignored_device>:
    ed7c:      	push	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
    ed80:      	subs	r9, r0, #0
    ed84:      	sub	sp, sp, #12
    ed88:      	mov	r8, r1
    ed8c:      	beq	0xeed4 <wlxs_compositor_is_ignored_device+0x158> @ imm = #0x140
    ed90:      	cmp	r1, #0
    ed94:      	beq	0xeeb0 <wlxs_compositor_is_ignored_device+0x134> @ imm = #0x114
    ed98:      	mov	r0, r1
    ed9c:      	mov	r1, sp
    eda0:      	bl	0xe29c <_start+0x1380>  @ imm = #-0xb0c
    eda4:      	cmn	r0, #1
    eda8:      	beq	0xee60 <wlxs_compositor_is_ignored_device+0xe4> @ imm = #0xb0
    edac:      	ldr	r11, [r9, #0x1c]
    edb0:      	add	r9, r9, #24
    edb4:      	ldr	r10, [pc, #0x13c]       @ 0xeef8 <wlxs_compositor_is_ignored_device+0x17c>
    edb8:      	cmp	r11, #0
    edbc:      	add	r10, pc, r10
    edc0:      	bne	0xedf8 <wlxs_compositor_is_ignored_device+0x7c> @ imm = #0x30
    edc4:      	b	0xee98 <wlxs_compositor_is_ignored_device+0x11c> @ imm = #0xcc
    edc8:      	ldrd	r6, r7, [sp]
    edcc:      	cmp	r7, r5
    edd0:      	cmpeq	r6, r4
    edd4:      	beq	0xee34 <wlxs_compositor_is_ignored_device+0xb8> @ imm = #0x58
    edd8:      	ldr	r0, [r11, #0x10]
    eddc:      	mov	r1, r8
    ede0:      	bl	0xcaf4 <strcmp@plt>     @ imm = #-0x22f4
    ede4:      	cmp	r0, #0
    ede8:      	beq	0xee34 <wlxs_compositor_is_ignored_device+0xb8> @ imm = #0x44
    edec:      	ldr	r11, [r11, #0x4]
    edf0:      	cmp	r11, #0
    edf4:      	beq	0xee80 <wlxs_compositor_is_ignored_device+0x104> @ imm = #0x84
    edf8:      	cmp	r9, r11
    edfc:      	beq	0xee54 <wlxs_compositor_is_ignored_device+0xd8> @ imm = #0x50
    ee00:      	ldrd	r4, r5, [r11, #8]
    ee04:      	orrs	r3, r4, r5
    ee08:      	bne	0xedc8 <wlxs_compositor_is_ignored_device+0x4c> @ imm = #-0x48
    ee0c:      	ldr	r0, [r11, #0x10]
    ee10:      	add	r1, r11, #8
    ee14:      	bl	0xe29c <_start+0x1380>  @ imm = #-0xb80
    ee18:      	cmn	r0, #1
    ee1c:      	beq	0xee40 <wlxs_compositor_is_ignored_device+0xc4> @ imm = #0x1c
    ee20:      	ldrd	r4, r5, [r11, #8]
    ee24:      	ldrd	r6, r7, [sp]
    ee28:      	cmp	r7, r5
    ee2c:      	cmpeq	r6, r4
    ee30:      	bne	0xedd8 <wlxs_compositor_is_ignored_device+0x5c> @ imm = #-0x60
    ee34:      	mov	r0, #1
    ee38:      	add	sp, sp, #12
    ee3c:      	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}
    ee40:      	mov	r0, #2
    ee44:      	mov	r1, r10
    ee48:      	ldr	r2, [r11, #0x10]
    ee4c:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0xfa4c
    ee50:      	b	0xee20 <wlxs_compositor_is_ignored_device+0xa4> @ imm = #-0x38
    ee54:      	mov	r0, #0
    ee58:      	add	sp, sp, #12
    ee5c:      	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}
    ee60:      	ldr	r1, [pc, #0x94]         @ 0xeefc <wlxs_compositor_is_ignored_device+0x180>
    ee64:      	mov	r0, #2
    ee68:      	mov	r2, r8
    ee6c:      	add	r1, pc, r1
    ee70:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0xfa28
    ee74:      	vmov.i32	d16, #0x0
    ee78:      	vstr	d16, [sp]
    ee7c:      	b	0xedac <wlxs_compositor_is_ignored_device+0x30> @ imm = #-0xd8
    ee80:      	ldr	r0, [pc, #0x78]         @ 0xef00 <wlxs_compositor_is_ignored_device+0x184>
    ee84:      	mov	r2, #320
    ee88:      	ldr	r3, [pc, #0x74]         @ 0xef04 <wlxs_compositor_is_ignored_device+0x188>
    ee8c:      	add	r0, pc, r0
    ee90:      	add	r1, pc, r3
    ee94:      	bl	0x1ea54 <npe_abort>     @ imm = #0xfbb8
    ee98:      	ldr	r2, [pc, #0x68]         @ 0xef08 <wlxs_compositor_is_ignored_device+0x18c>
    ee9c:      	ldr	r5, [pc, #0x68]         @ 0xef0c <wlxs_compositor_is_ignored_device+0x190>
    eea0:      	add	r0, pc, r2
    eea4:      	mov	r2, #320
    eea8:      	add	r1, pc, r5
    eeac:      	bl	0x1ea54 <npe_abort>     @ imm = #0xfba0
    eeb0:      	ldr	r7, [pc, #0x58]         @ 0xef10 <wlxs_compositor_is_ignored_device+0x194>
    eeb4:      	movw	r2, #0x135
    eeb8:      	ldr	lr, [pc, #0x54]         @ 0xef14 <wlxs_compositor_is_ignored_device+0x198>
    eebc:      	ldr	r1, [pc, #0x54]         @ 0xef18 <wlxs_compositor_is_ignored_device+0x19c>
    eec0:      	add	r12, pc, r7
    eec4:      	add	r0, pc, lr
    eec8:      	add	r3, r12, #244
    eecc:      	add	r1, pc, r1
    eed0:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x2810
    eed4:      	ldr	r8, [pc, #0x40]         @ 0xef1c <wlxs_compositor_is_ignored_device+0x1a0>
    eed8:      	mov	r2, #308
    eedc:      	ldr	r10, [pc, #0x3c]        @ 0xef20 <wlxs_compositor_is_ignored_device+0x1a4>
    eee0:      	ldr	r4, [pc, #0x3c]         @ 0xef24 <wlxs_compositor_is_ignored_device+0x1a8>
    eee4:      	add	r9, pc, r8
    eee8:      	add	r0, pc, r10
    eeec:      	add	r3, r9, #244
    eef0:      	add	r1, pc, r4
    eef4:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x2834
    eef8:      	strdeq	r1, r2, [r1], -r8
    eefc:      	andeq	r1, r1, r4, ror #9
    ef00:      	andeq	r1, r1, r4, ror r5
    ef04:      	andeq	r0, r1, r8, lsl r9
    ef08:      	strdeq	r1, r2, [r1], -r0
    ef0c:      	andeq	r0, r1, r0, lsl #18
    ef10:      	ldrdeq	r0, r1, [r1], -r8
    ef14:      	andeq	r1, r1, r12, lsl r4
    ef18:      	ldrdeq	r0, r1, [r1], -r12
    ef1c:      	strheq	r0, [r1], -r4
    ef20:      	andeq	r3, r1, r4, lsr r11
    ef24:      	strheq	r0, [r1], -r8
    ef28:      	push	{r3, r4, r5, r6, r7, r8, r9, r10, r11, lr}
    ef2c:      	mov	r6, r0
    ef30:      	ldr	r3, [r0, #0xb4]
    ef34:      	cmp	r3, #0
    ef38:      	beq	0xf230 <wlxs_compositor_is_ignored_device+0x4b4> @ imm = #0x2f0
    ef3c:      	ldr	r4, [r3, #0x4]
    ef40:      	sub	r5, r3, #16
    ef44:      	cmp	r4, #0
    ef48:      	beq	0xf218 <wlxs_compositor_is_ignored_device+0x49c> @ imm = #0x2c8
    ef4c:      	add	r8, r0, #176
    ef50:      	sub	r4, r4, #16
    ef54:      	cmp	r8, r3
    ef58:      	bne	0xef68 <wlxs_compositor_is_ignored_device+0x1ec> @ imm = #0x8
    ef5c:      	b	0xef8c <wlxs_compositor_is_ignored_device+0x210> @ imm = #0x28
    ef60:      	mov	r5, r4
    ef64:      	mov	r4, r1
    ef68:      	ldr	r0, [r5]
    ef6c:      	bl	0xc818 <wl_client_destroy@plt> @ imm = #-0x275c
    ef70:      	ldr	r0, [r4, #0x14]
    ef74:      	cmp	r0, #0
    ef78:      	beq	0xf1a0 <wlxs_compositor_is_ignored_device+0x424> @ imm = #0x220
    ef7c:      	add	r2, r4, #16
    ef80:      	sub	r1, r0, #16
    ef84:      	cmp	r8, r2
    ef88:      	bne	0xef60 <wlxs_compositor_is_ignored_device+0x1e4> @ imm = #-0x30
    ef8c:      	mov	r0, r8
    ef90:      	bl	0xc92c <wl_list_empty@plt> @ imm = #-0x266c
    ef94:      	cmp	r0, #0
    ef98:      	beq	0xf2d8 <wlxs_compositor_is_ignored_device+0x55c> @ imm = #0x338
    ef9c:      	ldr	r0, [r6, #0x1c]
    efa0:      	cmp	r0, #0
    efa4:      	beq	0xf2c0 <wlxs_compositor_is_ignored_device+0x544> @ imm = #0x314
    efa8:      	ldr	r4, [r0, #0x4]
    efac:      	cmp	r4, #0
    efb0:      	addne	r8, r6, #24
    efb4:      	bne	0xefd4 <wlxs_compositor_is_ignored_device+0x258> @ imm = #0x18
    efb8:      	b	0xf2a8 <wlxs_compositor_is_ignored_device+0x52c> @ imm = #0x2e8
    efbc:      	bl	0xc728 <free@plt>       @ imm = #-0x289c
    efc0:      	ldr	r5, [r4, #0x4]
    efc4:      	cmp	r5, #0
    efc8:      	beq	0xf200 <wlxs_compositor_is_ignored_device+0x484> @ imm = #0x230
    efcc:      	mov	r0, r4
    efd0:      	mov	r4, r5
    efd4:      	cmp	r8, r0
    efd8:      	bne	0xefbc <wlxs_compositor_is_ignored_device+0x240> @ imm = #-0x24
    efdc:      	mov	r8, r6
    efe0:      	mov	r5, #3
    efe4:      	mov	r7, #0
    efe8:      	ldr	r0, [r8, #0x5c]
    efec:      	bl	0xc728 <free@plt>       @ imm = #-0x28cc
    eff0:      	ldr	r0, [r8, #0x60]
    eff4:      	str	r7, [r8, #0x5c]
    eff8:      	cmp	r0, #0
    effc:      	beq	0xf008 <wlxs_compositor_is_ignored_device+0x28c> @ imm = #0x4
    f000:      	bl	0x14bc0 <wlxs_buffer_unref> @ imm = #0x5bb8
    f004:      	str	r7, [r8, #0x60]
    f008:      	subs	r5, r5, #1
    f00c:      	add	r8, r8, #28
    f010:      	bne	0xefe8 <wlxs_compositor_is_ignored_device+0x26c> @ imm = #-0x30
    f014:      	ldr	r9, [r6, #0xc]
    f018:      	cmp	r9, #0
    f01c:      	beq	0xf290 <wlxs_compositor_is_ignored_device+0x514> @ imm = #0x26c
    f020:      	add	r7, r6, #8
    f024:      	sub	r11, r9, #40
    f028:      	cmp	r7, r9
    f02c:      	beq	0xf050 <wlxs_compositor_is_ignored_device+0x2d4> @ imm = #0x1c
    f030:      	mov	r0, r11
    f034:      	bl	0x13734 <wlxs_load_image+0xdcc> @ imm = #0x46f8
    f038:      	ldr	r10, [r11, #0x2c]
    f03c:      	cmp	r10, #0
    f040:      	beq	0xf1e8 <wlxs_compositor_is_ignored_device+0x46c> @ imm = #0x1a0
    f044:      	cmp	r7, r10
    f048:      	sub	r11, r10, #40
    f04c:      	bne	0xf030 <wlxs_compositor_is_ignored_device+0x2b4> @ imm = #-0x24
    f050:      	ldr	r0, [r6, #0x38]
    f054:      	cmp	r0, #0
    f058:      	beq	0xf344 <wlxs_compositor_is_ignored_device+0x5c8> @ imm = #0x2e4
    f05c:      	ldr	r12, [r0, #0x4]
    f060:      	sub	r4, r0, #8
    f064:      	cmp	r12, #0
    f068:      	beq	0xf32c <wlxs_compositor_is_ignored_device+0x5b0> @ imm = #0x2bc
    f06c:      	add	r8, r6, #52
    f070:      	ldr	lr, [pc, #0x2e4]        @ 0xf35c <wlxs_compositor_is_ignored_device+0x5e0>
    f074:      	cmp	r0, r8
    f078:      	sub	r5, r12, #8
    f07c:      	add	r9, pc, lr
    f080:      	bne	0xf090 <wlxs_compositor_is_ignored_device+0x314> @ imm = #0x8
    f084:      	b	0xf0f4 <wlxs_compositor_is_ignored_device+0x378> @ imm = #0x68
    f088:      	mov	r4, r5
    f08c:      	mov	r5, r2
    f090:      	ldr	r11, [r4, #0x10]
    f094:      	ldr	r10, [r4, #0x4]
    f098:      	bl	0xc6d4 <wl_list_remove@plt> @ imm = #-0x29cc
    f09c:      	ldr	r3, [r4]
    f0a0:      	cmp	r3, #0
    f0a4:      	beq	0xf0b0 <wlxs_compositor_is_ignored_device+0x334> @ imm = #0x4
    f0a8:      	mov	r0, r4
    f0ac:      	blx	r3
    f0b0:      	mov	r0, r11
    f0b4:      	bl	0xc650 <dlclose@plt>    @ imm = #-0x2a6c
    f0b8:      	cmp	r0, #0
    f0bc:      	beq	0xf0d0 <wlxs_compositor_is_ignored_device+0x354> @ imm = #0xc
    f0c0:      	mov	r0, #0
    f0c4:      	mov	r1, r9
    f0c8:      	mov	r2, r10
    f0cc:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0xf7cc
    f0d0:      	mov	r0, r10
    f0d4:      	bl	0xc728 <free@plt>       @ imm = #-0x29b4
    f0d8:      	ldr	r4, [r5, #0xc]
    f0dc:      	cmp	r4, #0
    f0e0:      	beq	0xf1d0 <wlxs_compositor_is_ignored_device+0x454> @ imm = #0xe8
    f0e4:      	add	r0, r5, #8
    f0e8:      	sub	r2, r4, #8
    f0ec:      	cmp	r0, r8
    f0f0:      	bne	0xf088 <wlxs_compositor_is_ignored_device+0x30c> @ imm = #-0x70
    f0f4:      	ldr	r0, [r6, #0xc]
    f0f8:      	cmp	r0, #0
    f0fc:      	beq	0xf314 <wlxs_compositor_is_ignored_device+0x598> @ imm = #0x210
    f100:      	ldr	r1, [r0, #0x4]
    f104:      	sub	r5, r0, #40
    f108:      	cmp	r1, #0
    f10c:      	beq	0xf2fc <wlxs_compositor_is_ignored_device+0x580> @ imm = #0x1e8
    f110:      	cmp	r7, r0
    f114:      	sub	r9, r1, #40
    f118:      	bne	0xf128 <wlxs_compositor_is_ignored_device+0x3ac> @ imm = #0x8
    f11c:      	b	0xf154 <wlxs_compositor_is_ignored_device+0x3d8> @ imm = #0x30
    f120:      	mov	r5, r9
    f124:      	mov	r9, r8
    f128:      	mov	r0, r5
    f12c:      	bl	0x13cf0 <wlxs_input_group_fini> @ imm = #0x4bbc
    f130:      	mov	r0, r5
    f134:      	bl	0xc728 <free@plt>       @ imm = #-0x2a14
    f138:      	ldr	r5, [r9, #0x2c]
    f13c:      	cmp	r5, #0
    f140:      	beq	0xf1b8 <wlxs_compositor_is_ignored_device+0x43c> @ imm = #0x70
    f144:      	add	r12, r9, #40
    f148:      	sub	r8, r5, #40
    f14c:      	cmp	r7, r12
    f150:      	bne	0xf120 <wlxs_compositor_is_ignored_device+0x3a4> @ imm = #-0x38
    f154:      	add	r0, r6, #160
    f158:      	bl	0x137a8 <wlxs_load_image+0xe40> @ imm = #0x4648
    f15c:      	add	r0, r6, #32
    f160:      	bl	0xc92c <wl_list_empty@plt> @ imm = #-0x283c
    f164:      	cmp	r0, #0
    f168:      	beq	0xf26c <wlxs_compositor_is_ignored_device+0x4f0> @ imm = #0xfc
    f16c:      	add	r0, r6, #40
    f170:      	bl	0xc92c <wl_list_empty@plt> @ imm = #-0x284c
    f174:      	cmp	r0, #0
    f178:      	beq	0xf248 <wlxs_compositor_is_ignored_device+0x4cc> @ imm = #0xc8
    f17c:      	ldr	r0, [r6, #0x4]
    f180:      	bl	0x19364 <wlxs_shell_install_plugin+0xb8> @ imm = #0xa1dc
    f184:      	ldr	r0, [r6, #0x44]
    f188:      	bl	0x1e0b8 <ht_destroy>    @ imm = #0xef28
    f18c:      	ldr	r0, [r6, #0xb8]
    f190:      	bl	0x1e0b8 <ht_destroy>    @ imm = #0xef20
    f194:      	ldr	r0, [r6, #0xc0]
    f198:      	pop	{r3, r4, r5, r6, r7, r8, r9, r10, r11, lr}
    f19c:      	b	0xc728 <free@plt>       @ imm = #-0x2a7c
    f1a0:      	ldr	r8, [pc, #0x1b8]        @ 0xf360 <wlxs_compositor_is_ignored_device+0x5e4>
    f1a4:      	mov	r2, #372
    f1a8:      	ldr	r6, [pc, #0x1b4]        @ 0xf364 <wlxs_compositor_is_ignored_device+0x5e8>
    f1ac:      	add	r0, pc, r8
    f1b0:      	add	r1, pc, r6
    f1b4:      	bl	0x1ea54 <npe_abort>     @ imm = #0xf898
    f1b8:      	ldr	r2, [pc, #0x1a8]        @ 0xf368 <wlxs_compositor_is_ignored_device+0x5ec>
    f1bc:      	ldr	r1, [pc, #0x1a8]        @ 0xf36c <wlxs_compositor_is_ignored_device+0x5f0>
    f1c0:      	add	r0, pc, r2
    f1c4:      	mov	r2, #408
    f1c8:      	add	r1, pc, r1
    f1cc:      	bl	0x1ea54 <npe_abort>     @ imm = #0xf880
    f1d0:      	ldr	r7, [pc, #0x198]        @ 0xf370 <wlxs_compositor_is_ignored_device+0x5f4>
    f1d4:      	movw	r2, #0x193
    f1d8:      	ldr	lr, [pc, #0x194]        @ 0xf374 <wlxs_compositor_is_ignored_device+0x5f8>
    f1dc:      	add	r0, pc, r7
    f1e0:      	add	r1, pc, lr
    f1e4:      	bl	0x1ea54 <npe_abort>     @ imm = #0xf868
    f1e8:      	ldr	r2, [pc, #0x188]        @ 0xf378 <wlxs_compositor_is_ignored_device+0x5fc>
    f1ec:      	ldr	r1, [pc, #0x188]        @ 0xf37c <wlxs_compositor_is_ignored_device+0x600>
    f1f0:      	add	r0, pc, r2
    f1f4:      	movw	r2, #0x18e
    f1f8:      	add	r1, pc, r1
    f1fc:      	bl	0x1ea54 <npe_abort>     @ imm = #0xf850
    f200:      	ldr	r7, [pc, #0x178]        @ 0xf380 <wlxs_compositor_is_ignored_device+0x604>
    f204:      	mov	r2, #380
    f208:      	ldr	lr, [pc, #0x174]        @ 0xf384 <wlxs_compositor_is_ignored_device+0x608>
    f20c:      	add	r0, pc, r7
    f210:      	add	r1, pc, lr
    f214:      	bl	0x1ea54 <npe_abort>     @ imm = #0xf838
    f218:      	ldr	r7, [pc, #0x168]        @ 0xf388 <wlxs_compositor_is_ignored_device+0x60c>
    f21c:      	mov	r2, #372
    f220:      	ldr	lr, [pc, #0x164]        @ 0xf38c <wlxs_compositor_is_ignored_device+0x610>
    f224:      	add	r0, pc, r7
    f228:      	add	r1, pc, lr
    f22c:      	bl	0x1ea54 <npe_abort>     @ imm = #0xf820
    f230:      	ldr	r11, [pc, #0x158]       @ 0xf390 <wlxs_compositor_is_ignored_device+0x614>
    f234:      	mov	r2, #372
    f238:      	ldr	r10, [pc, #0x154]       @ 0xf394 <wlxs_compositor_is_ignored_device+0x618>
    f23c:      	add	r0, pc, r11
    f240:      	add	r1, pc, r10
    f244:      	bl	0x1ea54 <npe_abort>     @ imm = #0xf808
    f248:      	ldr	r6, [pc, #0x148]        @ 0xf398 <wlxs_compositor_is_ignored_device+0x61c>
    f24c:      	movw	r2, #0x1a1
    f250:      	ldr	lr, [pc, #0x144]        @ 0xf39c <wlxs_compositor_is_ignored_device+0x620>
    f254:      	ldr	r9, [pc, #0x144]        @ 0xf3a0 <wlxs_compositor_is_ignored_device+0x624>
    f258:      	add	r7, pc, r6
    f25c:      	add	r0, pc, lr
    f260:      	add	r3, r7, #280
    f264:      	add	r1, pc, r9
    f268:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x2ba8
    f26c:      	ldr	r11, [pc, #0x130]       @ 0xf3a4 <wlxs_compositor_is_ignored_device+0x628>
    f270:      	mov	r2, #416
    f274:      	ldr	r3, [pc, #0x12c]        @ 0xf3a8 <wlxs_compositor_is_ignored_device+0x62c>
    f278:      	ldr	r4, [pc, #0x12c]        @ 0xf3ac <wlxs_compositor_is_ignored_device+0x630>
    f27c:      	add	r10, pc, r11
    f280:      	add	r0, pc, r3
    f284:      	add	r3, r10, #280
    f288:      	add	r1, pc, r4
    f28c:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x2bcc
    f290:      	ldr	r0, [pc, #0x118]        @ 0xf3b0 <wlxs_compositor_is_ignored_device+0x634>
    f294:      	movw	r2, #0x18e
    f298:      	ldr	r12, [pc, #0x114]       @ 0xf3b4 <wlxs_compositor_is_ignored_device+0x638>
    f29c:      	add	r0, pc, r0
    f2a0:      	add	r1, pc, r12
    f2a4:      	bl	0x1ea54 <npe_abort>     @ imm = #0xf7a8
    f2a8:      	ldr	r11, [pc, #0x108]       @ 0xf3b8 <wlxs_compositor_is_ignored_device+0x63c>
    f2ac:      	mov	r2, #380
    f2b0:      	ldr	r10, [pc, #0x104]       @ 0xf3bc <wlxs_compositor_is_ignored_device+0x640>
    f2b4:      	add	r0, pc, r11
    f2b8:      	add	r1, pc, r10
    f2bc:      	bl	0x1ea54 <npe_abort>     @ imm = #0xf790
    f2c0:      	ldr	r3, [pc, #0xf8]         @ 0xf3c0 <wlxs_compositor_is_ignored_device+0x644>
    f2c4:      	mov	r2, #380
    f2c8:      	ldr	r9, [pc, #0xf4]         @ 0xf3c4 <wlxs_compositor_is_ignored_device+0x648>
    f2cc:      	add	r0, pc, r3
    f2d0:      	add	r1, pc, r9
    f2d4:      	bl	0x1ea54 <npe_abort>     @ imm = #0xf778
    f2d8:      	ldr	r2, [pc, #0xe8]         @ 0xf3c8 <wlxs_compositor_is_ignored_device+0x64c>
    f2dc:      	ldr	r0, [pc, #0xe8]         @ 0xf3cc <wlxs_compositor_is_ignored_device+0x650>
    f2e0:      	ldr	r12, [pc, #0xe8]        @ 0xf3d0 <wlxs_compositor_is_ignored_device+0x654>
    f2e4:      	add	r1, pc, r2
    f2e8:      	add	r3, r1, #280
    f2ec:      	movw	r2, #0x179
    f2f0:      	add	r0, pc, r0
    f2f4:      	add	r1, pc, r12
    f2f8:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x2c38
    f2fc:      	ldr	r0, [pc, #0xd0]         @ 0xf3d4 <wlxs_compositor_is_ignored_device+0x658>
    f300:      	mov	r2, #408
    f304:      	ldr	r12, [pc, #0xcc]        @ 0xf3d8 <wlxs_compositor_is_ignored_device+0x65c>
    f308:      	add	r0, pc, r0
    f30c:      	add	r1, pc, r12
    f310:      	bl	0x1ea54 <npe_abort>     @ imm = #0xf73c
    f314:      	ldr	r8, [pc, #0xc0]         @ 0xf3dc <wlxs_compositor_is_ignored_device+0x660>
    f318:      	mov	r2, #408
    f31c:      	ldr	r6, [pc, #0xbc]         @ 0xf3e0 <wlxs_compositor_is_ignored_device+0x664>
    f320:      	add	r0, pc, r8
    f324:      	add	r1, pc, r6
    f328:      	bl	0x1ea54 <npe_abort>     @ imm = #0xf724
    f32c:      	ldr	r11, [pc, #0xb0]        @ 0xf3e4 <wlxs_compositor_is_ignored_device+0x668>
    f330:      	movw	r2, #0x193
    f334:      	ldr	r10, [pc, #0xac]        @ 0xf3e8 <wlxs_compositor_is_ignored_device+0x66c>
    f338:      	add	r0, pc, r11
    f33c:      	add	r1, pc, r10
    f340:      	bl	0x1ea54 <npe_abort>     @ imm = #0xf70c
    f344:      	ldr	r3, [pc, #0xa0]         @ 0xf3ec <wlxs_compositor_is_ignored_device+0x670>
    f348:      	movw	r2, #0x193
    f34c:      	ldr	r9, [pc, #0x9c]         @ 0xf3f0 <wlxs_compositor_is_ignored_device+0x674>
    f350:      	add	r0, pc, r3
    f354:      	add	r1, pc, r9
    f358:      	bl	0x1ea54 <npe_abort>     @ imm = #0xf6f4
    f35c:      	andeq	r1, r1, r0, ror #8
    f360:      	muleq	r1, r4, r2
    f364:      	strdeq	r0, r1, [r1], -r8
    f368:      	ldrdeq	r1, r2, [r1], -r4
    f36c:      	andeq	r0, r1, r0, ror #11
    f370:      	andeq	r1, r1, r4, lsr #6
    f374:      	andeq	r0, r1, r8, asr #11
    f378:      	andeq	r1, r1, r4, lsr #5
    f37c:      	strheq	r0, [r1], -r0
    f380:      	andeq	r1, r1, r8, ror r2
    f384:      	muleq	r1, r8, r5
    f388:      	andeq	r1, r1, r12, lsl #4
    f38c:      	andeq	r0, r1, r0, lsl #11
    f390:      	ldrdeq	r1, r2, [r1], -r4
    f394:      	andeq	r0, r1, r8, ror #10
    f398:      	andeq	r0, r1, r0, asr #4
    f39c:      	strdeq	r1, r2, [r1], -r0
    f3a0:      	andeq	r0, r1, r4, asr #10
    f3a4:      	andeq	r0, r1, r12, lsl r2
    f3a8:      	andeq	r1, r1, r8, lsr #5
    f3ac:      	andeq	r0, r1, r0, lsr #10
    f3b0:      	andeq	r0, r1, r4, lsr #13
    f3b4:      	andeq	r0, r1, r8, lsl #10
    f3b8:      	andeq	r1, r1, r0, asr #3
    f3bc:      	strdeq	r0, r1, [r1], -r0
    f3c0:      	andeq	r1, r1, r4, asr #1
    f3c4:      	ldrdeq	r0, r1, [r1], -r8
    f3c8:      	strheq	r0, [r1], -r4
    f3cc:      	andeq	r1, r1, r0, ror #2
    f3d0:      	strheq	r0, [r1], -r4
    f3d4:      	andeq	r1, r1, r12, lsl #4
    f3d8:      	muleq	r1, r12, r4
    f3dc:      	andeq	r0, r1, r0, lsr #12
    f3e0:      	andeq	r0, r1, r4, lsl #9
    f3e4:      	muleq	r1, r0, r1
    f3e8:      	andeq	r0, r1, r12, ror #8
    f3ec:      	andeq	r1, r1, r8, asr r1
    f3f0:      	andeq	r0, r1, r4, asr r4
    f3f4:      	push	{r3, r4, r5, lr}
    f3f8:      	subs	r4, r1, #0
    f3fc:      	mov	r5, r0
    f400:      	beq	0xf474 <wlxs_compositor_is_ignored_device+0x6f8> @ imm = #0x6c
    f404:      	ldr	r1, [r4, #0xf4]
    f408:      	cmp	r1, #0
    f40c:      	beq	0xf450 <wlxs_compositor_is_ignored_device+0x6d4> @ imm = #0x3c
    f410:      	ldr	r0, [r0, #0xb8]
    f414:      	mov	r2, #0
    f418:      	bl	0x1e120 <ht_exists>     @ imm = #0xed00
    f41c:      	cmp	r0, #0
    f420:      	beq	0xf43c <wlxs_compositor_is_ignored_device+0x6c0> @ imm = #0x14
    f424:      	ldr	r1, [pc, #0x6c]         @ 0xf498 <wlxs_compositor_is_ignored_device+0x71c>
    f428:      	mov	r0, #1
    f42c:      	ldr	r2, [r4, #0xf4]
    f430:      	add	r1, pc, r1
    f434:      	pop	{r3, r4, r5, lr}
    f438:      	b	0x1e8a0 <wlxs_log>      @ imm = #0xf460
    f43c:      	ldr	r0, [r5, #0xb8]
    f440:      	mov	r2, r4
    f444:      	ldr	r1, [r4, #0xf4]
    f448:      	pop	{r3, r4, r5, lr}
    f44c:      	b	0x1dd58 <ht_set>        @ imm = #0xe904
    f450:      	ldr	r3, [pc, #0x44]         @ 0xf49c <wlxs_compositor_is_ignored_device+0x720>
    f454:      	mov	r2, #468
    f458:      	ldr	r0, [pc, #0x40]         @ 0xf4a0 <wlxs_compositor_is_ignored_device+0x724>
    f45c:      	ldr	lr, [pc, #0x40]         @ 0xf4a4 <wlxs_compositor_is_ignored_device+0x728>
    f460:      	add	r12, pc, r3
    f464:      	add	r0, pc, r0
    f468:      	add	r3, r12, #296
    f46c:      	add	r1, pc, lr
    f470:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x2db0
    f474:      	ldr	r2, [pc, #0x2c]         @ 0xf4a8 <wlxs_compositor_is_ignored_device+0x72c>
    f478:      	ldr	r5, [pc, #0x2c]         @ 0xf4ac <wlxs_compositor_is_ignored_device+0x730>
    f47c:      	ldr	r1, [pc, #0x2c]         @ 0xf4b0 <wlxs_compositor_is_ignored_device+0x734>
    f480:      	add	r4, pc, r2
    f484:      	add	r0, pc, r5
    f488:      	movw	r2, #0x1d3
    f48c:      	add	r3, r4, #296
    f490:      	add	r1, pc, r1
    f494:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x2dd4
    f498:      	andeq	r1, r1, r12, asr r1
    f49c:      	andeq	r0, r1, r8, lsr r0
    f4a0:      	andeq	r1, r1, r12, lsl r1
    f4a4:      	andeq	r0, r1, r12, lsr r3
    f4a8:      	andeq	r0, r1, r8, lsl r0
    f4ac:      	strdeq	r1, r2, [r1], -r4
    f4b0:      	andeq	r0, r1, r8, lsl r3
    f4b4:      	cmp	r1, #0
    f4b8:      	push	{r3, lr}
    f4bc:      	beq	0xf4d8 <wlxs_compositor_is_ignored_device+0x75c> @ imm = #0x14
    f4c0:      	ldr	r1, [r1, #0xf4]
    f4c4:      	cmp	r1, #0
    f4c8:      	beq	0xf4fc <wlxs_compositor_is_ignored_device+0x780> @ imm = #0x2c
    f4cc:      	ldr	r0, [r0, #0xb8]
    f4d0:      	pop	{r3, lr}
    f4d4:      	b	0x1e25c <ht_remove>     @ imm = #0xed80
    f4d8:      	ldr	r2, [pc, #0x40]         @ 0xf520 <wlxs_compositor_is_ignored_device+0x7a4>
    f4dc:      	ldr	r3, [pc, #0x40]         @ 0xf524 <wlxs_compositor_is_ignored_device+0x7a8>
    f4e0:      	ldr	r1, [pc, #0x40]         @ 0xf528 <wlxs_compositor_is_ignored_device+0x7ac>
    f4e4:      	add	lr, pc, r2
    f4e8:      	add	r0, pc, r3
    f4ec:      	movw	r2, #0x1e2
    f4f0:      	add	r3, lr, #324
    f4f4:      	add	r1, pc, r1
    f4f8:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x2e38
    f4fc:      	ldr	r3, [pc, #0x28]         @ 0xf52c <wlxs_compositor_is_ignored_device+0x7b0>
    f500:      	movw	r2, #0x1e3
    f504:      	ldr	r0, [pc, #0x24]         @ 0xf530 <wlxs_compositor_is_ignored_device+0x7b4>
    f508:      	ldr	r12, [pc, #0x24]        @ 0xf534 <wlxs_compositor_is_ignored_device+0x7b8>
    f50c:      	add	r1, pc, r3
    f510:      	add	r3, r1, #324
    f514:      	add	r0, pc, r0
    f518:      	add	r1, pc, r12
    f51c:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x2e5c
    f520:      	strheq	pc, [r0], -r4
    f524:      	muleq	r1, r0, r0
    f528:      	strheq	r0, [r1], -r4
    f52c:      	andeq	pc, r0, r12, lsl #31
    f530:      	andeq	r1, r1, r12, rrx
    f534:      	muleq	r1, r0, r2

0000f538 <wlxs_compositor_find_view>:
    f538:      	cmp	r1, #0
    f53c:      	push	{r3, lr}
    f540:      	beq	0xf558 <wlxs_compositor_find_view+0x20> @ imm = #0x10
    f544:      	cmp	r0, #0
    f548:      	beq	0xf57c <wlxs_compositor_find_view+0x44> @ imm = #0x2c
    f54c:      	ldr	r0, [r0, #0xb8]
    f550:      	pop	{r3, lr}
    f554:      	b	0x1e200 <ht_get>        @ imm = #0xeca4
    f558:      	ldr	r2, [pc, #0x40]         @ 0xf5a0 <wlxs_compositor_find_view+0x68>
    f55c:      	ldr	r3, [pc, #0x40]         @ 0xf5a4 <wlxs_compositor_find_view+0x6c>
    f560:      	ldr	r1, [pc, #0x40]         @ 0xf5a8 <wlxs_compositor_find_view+0x70>
    f564:      	add	lr, pc, r2
    f568:      	add	r0, pc, r3
    f56c:      	movw	r2, #0x1eb
    f570:      	add	r3, lr, #352
    f574:      	add	r1, pc, r1
    f578:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x2eb8
    f57c:      	ldr	r3, [pc, #0x28]         @ 0xf5ac <wlxs_compositor_find_view+0x74>
    f580:      	mov	r2, #492
    f584:      	ldr	r0, [pc, #0x24]         @ 0xf5b0 <wlxs_compositor_find_view+0x78>
    f588:      	ldr	r12, [pc, #0x24]        @ 0xf5b4 <wlxs_compositor_find_view+0x7c>
    f58c:      	add	r1, pc, r3
    f590:      	add	r3, r1, #352
    f594:      	add	r0, pc, r0
    f598:      	add	r1, pc, r12
    f59c:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x2edc
    f5a0:      	andeq	pc, r0, r4, lsr pc
    f5a4:      	andeq	r1, r1, r0, asr #32
    f5a8:      	andeq	r0, r1, r4, lsr r2
    f5ac:      	andeq	pc, r0, r12, lsl #30
    f5b0:      	andeq	r3, r1, r8, lsl #9
    f5b4:      	andeq	r0, r1, r0, lsl r2

0000f5b8 <wlxs_compositor_get_views_table>:
    f5b8:      	cmp	r0, #0
    f5bc:      	push	{r3, lr}
    f5c0:      	beq	0xf5cc <wlxs_compositor_get_views_table+0x14> @ imm = #0x4
    f5c4:      	ldr	r0, [r0, #0xb8]
    f5c8:      	pop	{r3, pc}
    f5cc:      	ldr	r3, [pc, #0x1c]         @ 0xf5f0 <wlxs_compositor_get_views_table+0x38>
    f5d0:      	movw	r2, #0x1f3
    f5d4:      	ldr	r0, [pc, #0x18]         @ 0xf5f4 <wlxs_compositor_get_views_table+0x3c>
    f5d8:      	ldr	r12, [pc, #0x18]        @ 0xf5f8 <wlxs_compositor_get_views_table+0x40>
    f5dc:      	add	r1, pc, r3
    f5e0:      	add	r3, r1, #380
    f5e4:      	add	r0, pc, r0
    f5e8:      	add	r1, pc, r12
    f5ec:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x2f2c
    f5f0:      	strheq	pc, [r0], -r12
    f5f4:      	andeq	r3, r1, r8, lsr r4
    f5f8:      	andeq	r0, r1, r0, asr #3
    f5fc:      	cmp	r1, #2
    f600:      	push	{r4, r5, r6, r7, lr}
    f604:      	mov	r4, r1
    f608:      	sub	sp, sp, #20
    f60c:      	mov	r5, r0
    f610:      	mov	r6, r2
    f614:      	mov	r7, r3
    f618:      	bhi	0xf688 <wlxs_compositor_get_views_table+0xd0> @ imm = #0x68
    f61c:      	mov	r0, r2
    f620:      	add	r3, sp, #12
    f624:      	add	r1, sp, #4
    f628:      	add	r2, sp, #8
    f62c:      	bl	0x12968 <wlxs_load_image> @ imm = #0x3334
    f630:      	subs	r3, r0, #0
    f634:      	beq	0xf674 <wlxs_compositor_get_views_table+0xbc> @ imm = #0x38
    f638:      	rsb	r1, r4, r4, lsl #3
    f63c:      	ldr	r12, [sp, #0x4]
    f640:      	ldr	r0, [sp, #0x8]
    f644:      	lsl	r2, r1, #2
    f648:      	ldr	lr, [sp, #0xc]
    f64c:      	add	r4, r2, #72
    f650:      	add	r6, r5, r4
    f654:      	str	r3, [r6, #0x14]
    f658:      	ldr	r3, [sp, #0x28]
    f65c:      	str	r7, [r5, r4]
    f660:      	str	r0, [r6, #0xc]
    f664:      	stmib	r6, {r3, r12}
    f668:      	str	lr, [r6, #0x10]
    f66c:      	add	sp, sp, #20
    f670:      	pop	{r4, r5, r6, r7, pc}
    f674:      	ldr	r12, [pc, #0x30]        @ 0xf6ac <wlxs_compositor_get_views_table+0xf4>
    f678:      	mov	r2, r6
    f67c:      	add	r1, pc, r12
    f680:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0xf218
    f684:      	b	0xf66c <wlxs_compositor_get_views_table+0xb4> @ imm = #-0x20
    f688:      	ldr	r5, [pc, #0x20]         @ 0xf6b0 <wlxs_compositor_get_views_table+0xf8>
    f68c:      	movw	r2, #0x21b
    f690:      	ldr	r3, [pc, #0x1c]         @ 0xf6b4 <wlxs_compositor_get_views_table+0xfc>
    f694:      	ldr	r1, [pc, #0x1c]         @ 0xf6b8 <wlxs_compositor_get_views_table+0x100>
    f698:      	add	r7, pc, r5
    f69c:      	add	r0, pc, r3
    f6a0:      	add	r3, r7, #412
    f6a4:      	add	r1, pc, r1
    f6a8:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x2fe8
    f6ac:      	andeq	r0, r1, r4, asr #30
    f6b0:      	andeq	pc, r0, r0, lsl #28
    f6b4:      	andeq	r0, r1, r0, lsl pc
    f6b8:      	andeq	r0, r1, r4, lsl #2
    f6bc:      	push	{r4, r5, r6, r7, r8, r9, r10, lr}
    f6c0:      	mov	r5, r1
    f6c4:      	ldr	r4, [r0, #0xc0]
    f6c8:      	cmp	r4, #0
    f6cc:      	beq	0xf78c <wlxs_compositor_get_views_table+0x1d4> @ imm = #0xb8
    f6d0:      	ldr	r8, [r4]
    f6d4:      	cmp	r8, #0
    f6d8:      	beq	0xf7d4 <wlxs_compositor_get_views_table+0x21c> @ imm = #0xf4
    f6dc:      	rsb	r0, r4, r8
    f6e0:      	asr	r8, r0, #2
    f6e4:      	sub	r3, r8, #1
    f6e8:      	cmp	r3, #63
    f6ec:      	bhi	0xf7b0 <wlxs_compositor_get_views_table+0x1f8> @ imm = #0xbc
    f6f0:      	ldr	r9, [pc, #0x100]        @ 0xf7f8 <wlxs_compositor_get_views_table+0x240>
    f6f4:      	mov	r6, #0
    f6f8:      	ldr	r10, [pc, #0xfc]        @ 0xf7fc <wlxs_compositor_get_views_table+0x244>
    f6fc:      	add	r9, pc, r9
    f700:      	add	r10, pc, r10
    f704:      	ldr	r0, [r4]
    f708:      	mov	r1, r5
    f70c:      	mov	r2, #0
    f710:      	mov	r7, r4
    f714:      	bl	0xc980 <fnmatch@plt>    @ imm = #-0x2d9c
    f718:      	add	r4, r4, #4
    f71c:      	cmp	r0, #0
    f720:      	beq	0xf754 <wlxs_compositor_get_views_table+0x19c> @ imm = #0x2c
    f724:      	cmp	r0, #1
    f728:      	bne	0xf774 <wlxs_compositor_get_views_table+0x1bc> @ imm = #0x44
    f72c:      	mov	r0, #3
    f730:      	mov	r1, r10
    f734:      	mov	r2, r5
    f738:      	ldr	r3, [r4, #-0x4]
    f73c:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0xf15c
    f740:      	add	r6, r6, #1
    f744:      	cmp	r6, r8
    f748:      	bne	0xf704 <wlxs_compositor_get_views_table+0x14c> @ imm = #-0x4c
    f74c:      	mov	r0, #0
    f750:      	pop	{r4, r5, r6, r7, r8, r9, r10, pc}
    f754:      	ldr	r1, [pc, #0xa4]         @ 0xf800 <wlxs_compositor_get_views_table+0x248>
    f758:      	mov	r2, r5
    f75c:      	ldr	r3, [r7]
    f760:      	mov	r0, #3
    f764:      	add	r1, pc, r1
    f768:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0xf130
    f76c:      	mov	r0, #1
    f770:      	pop	{r4, r5, r6, r7, r8, r9, r10, pc}
    f774:      	mov	r0, #0
    f778:      	mov	r1, r9
    f77c:      	mov	r2, r5
    f780:      	ldr	r3, [r4, #-0x4]
    f784:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0xf114
    f788:      	b	0xf740 <wlxs_compositor_get_views_table+0x188> @ imm = #-0x50
    f78c:      	ldr	r0, [pc, #0x70]         @ 0xf804 <wlxs_compositor_get_views_table+0x24c>
    f790:      	movw	r2, #0x342
    f794:      	ldr	r9, [pc, #0x6c]         @ 0xf808 <wlxs_compositor_get_views_table+0x250>
    f798:      	ldr	r10, [pc, #0x6c]        @ 0xf80c <wlxs_compositor_get_views_table+0x254>
    f79c:      	add	r3, pc, r0
    f7a0:      	add	r3, r3, #440
    f7a4:      	add	r0, pc, r9
    f7a8:      	add	r1, pc, r10
    f7ac:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x30ec
    f7b0:      	ldr	r2, [pc, #0x58]         @ 0xf810 <wlxs_compositor_get_views_table+0x258>
    f7b4:      	ldr	r5, [pc, #0x58]         @ 0xf814 <wlxs_compositor_get_views_table+0x25c>
    f7b8:      	ldr	r6, [pc, #0x58]         @ 0xf818 <wlxs_compositor_get_views_table+0x260>
    f7bc:      	add	r4, pc, r2
    f7c0:      	add	r0, pc, r5
    f7c4:      	movw	r2, #0x346
    f7c8:      	add	r3, r4, #440
    f7cc:      	add	r1, pc, r6
    f7d0:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x3110
    f7d4:      	ldr	r7, [pc, #0x40]         @ 0xf81c <wlxs_compositor_get_views_table+0x264>
    f7d8:      	movw	r2, #0x343
    f7dc:      	ldr	lr, [pc, #0x3c]         @ 0xf820 <wlxs_compositor_get_views_table+0x268>
    f7e0:      	ldr	r8, [pc, #0x3c]         @ 0xf824 <wlxs_compositor_get_views_table+0x26c>
    f7e4:      	add	r12, pc, r7
    f7e8:      	add	r0, pc, lr
    f7ec:      	add	r3, r12, #440
    f7f0:      	add	r1, pc, r8
    f7f4:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x3134
    f7f8:      	andeq	r0, r1, r0, asr #30
    f7fc:      	andeq	r0, r1, r12, lsl pc
    f800:      	andeq	r0, r1, r0, lsr #29
    f804:      	<unknown>
    f808:      	andeq	r0, r1, r4, lsr lr
    f80c:      	andeq	r0, r1, r0
    f810:      	<unknown>
    f814:      	andeq	r0, r1, r0, lsr lr
    f818:      	<unknown>
    f81c:      	strheq	pc, [r0], -r4
    f820:      	strdeq	r0, r1, [r1], -r12
    f824:      	strheq	pc, [r0], -r8
    f828:      	push	{r4, r5, r6, r7, r8, r9, lr}
    f82c:      	sub	sp, sp, #52
    f830:      	ldr	r3, [pc, #0x47c]        @ 0xfcb4 <wlxs_compositor_get_views_table+0x6fc>
    f834:      	mov	r4, r1
    f838:      	add	r2, sp, #48
    f83c:      	ldr	r1, [pc, #0x474]        @ 0xfcb8 <wlxs_compositor_get_views_table+0x700>
    f840:      	add	r5, pc, r3
    f844:      	mov	r7, r0
    f848:      	str	r5, [r2, #-0x18]!
    f84c:      	add	r1, pc, r1
    f850:      	mov	r0, r4
    f854:      	mov	r6, #0
    f858:      	str	r6, [sp, #0x8]
    f85c:      	add	r8, sp, #16
    f860:      	str	r6, [sp, #0xc]
    f864:      	str	r6, [sp, #0x10]
    f868:      	str	r6, [sp, #0x14]
    f86c:      	bl	0x1145c <wlxs_config_get_string> @ imm = #0x1be8
    f870:      	ldr	r2, [pc, #0x444]        @ 0xfcbc <wlxs_compositor_get_views_table+0x704>
    f874:      	ldr	r0, [sp, #0x18]
    f878:      	add	r1, pc, r2
    f87c:      	ldr	r9, [pc, #0x43c]        @ 0xfcc0 <wlxs_compositor_get_views_table+0x708>
    f880:      	bl	0xcaf4 <strcmp@plt>     @ imm = #-0x2d94
    f884:      	mov	r2, r8
    f888:      	add	r1, pc, r9
    f88c:      	rsbs	r12, r0, #1
    f890:      	mov	r0, r4
    f894:      	movlo	r12, #0
    f898:      	strb	r12, [r7, #0x9c]
    f89c:      	bl	0x1145c <wlxs_config_get_string> @ imm = #0x1bb8
    f8a0:      	subs	r5, r0, #0
    f8a4:      	beq	0xfba8 <wlxs_compositor_get_views_table+0x5f0> @ imm = #0x2fc
    f8a8:      	mov	r2, r8
    f8ac:      	ldr	r8, [pc, #0x410]        @ 0xfcc4 <wlxs_compositor_get_views_table+0x70c>
    f8b0:      	mov	r0, r4
    f8b4:      	add	r1, pc, r8
    f8b8:      	bl	0x1145c <wlxs_config_get_string> @ imm = #0x1b9c
    f8bc:      	subs	r5, r0, #0
    f8c0:      	beq	0xfb4c <wlxs_compositor_get_views_table+0x594> @ imm = #0x284
    f8c4:      	ldr	r1, [pc, #0x3fc]        @ 0xfcc8 <wlxs_compositor_get_views_table+0x710>
    f8c8:      	mov	r0, r4
    f8cc:      	ldr	r6, [pc, #0x3f8]        @ 0xfccc <wlxs_compositor_get_views_table+0x714>
    f8d0:      	add	r1, pc, r1
    f8d4:      	ldr	r5, [pc, #0x3f4]        @ 0xfcd0 <wlxs_compositor_get_views_table+0x718>
    f8d8:      	bl	0x116f0 <wlxs_config_get_flag> @ imm = #0x1e10
    f8dc:      	add	r1, pc, r6
    f8e0:      	add	r6, sp, #20
    f8e4:      	eor	r8, r0, #1
    f8e8:      	mov	r0, r4
    f8ec:      	strb	r8, [r7, #0x9d]
    f8f0:      	bl	0x116f0 <wlxs_config_get_flag> @ imm = #0x1df8
    f8f4:      	ldr	r2, [pc, #0x3d8]        @ 0xfcd4 <wlxs_compositor_get_views_table+0x71c>
    f8f8:      	add	r1, pc, r2
    f8fc:      	add	r2, r7, #48
    f900:      	eor	r9, r0, #1
    f904:      	mov	r0, r4
    f908:      	strb	r9, [r7, #0x9e]
    f90c:      	bl	0x11528 <wlxs_config_get_int> @ imm = #0x1c14
    f910:      	ldr	r12, [pc, #0x3c0]       @ 0xfcd8 <wlxs_compositor_get_views_table+0x720>
    f914:      	mov	r0, r4
    f918:      	add	r1, pc, r5
    f91c:      	add	r3, pc, r12
    f920:      	mov	r2, r7
    f924:      	bl	0x1189c <wlxs_config_has_any+0x104> @ imm = #0x1f70
    f928:      	ldr	r3, [pc, #0x3ac]        @ 0xfcdc <wlxs_compositor_get_views_table+0x724>
    f92c:      	mov	r2, r6
    f930:      	mov	r0, r4
    f934:      	add	r1, pc, r3
    f938:      	bl	0x1145c <wlxs_config_get_string> @ imm = #0x1b1c
    f93c:      	cmp	r0, #0
    f940:      	beq	0xfb38 <wlxs_compositor_get_views_table+0x580> @ imm = #0x1f0
    f944:      	ldr	r0, [pc, #0x394]        @ 0xfce0 <wlxs_compositor_get_views_table+0x728>
    f948:      	add	r8, sp, #32
    f94c:      	mov	r5, #49
    f950:      	add	lr, pc, r0
    f954:      	mov	r9, r8
    f958:      	ldm	lr, {r0, r1, r2, r3}
    f95c:      	lsr	r12, r3, #16
    f960:      	stm	r9!, {r0, r1, r2}
    f964:      	strh	r3, [r9], #2
    f968:      	strb	r12, [r9]
    f96c:      	mov	r0, r4
    f970:      	mov	r1, r8
    f974:      	mov	r2, r6
    f978:      	bl	0x1145c <wlxs_config_get_string> @ imm = #0x1adc
    f97c:      	cmp	r0, #0
    f980:      	bne	0xf9a4 <wlxs_compositor_get_views_table+0x3ec> @ imm = #0x1c
    f984:      	ldr	r1, [sp, #0x14]
    f988:      	mov	r0, r7
    f98c:      	bl	0xec20 <wlxs_compositor_ignore_ev_device> @ imm = #-0xd74
    f990:      	add	r1, r5, #1
    f994:      	strb	r5, [sp, #0x2d]
    f998:      	uxtb	r5, r1
    f99c:      	cmp	r5, #59
    f9a0:      	bne	0xf96c <wlxs_compositor_get_views_table+0x3b4> @ imm = #-0x3c
    f9a4:      	ldr	r2, [pc, #0x338]        @ 0xfce4 <wlxs_compositor_get_views_table+0x72c>
    f9a8:      	mov	r0, r4
    f9ac:      	add	r9, pc, r2
    f9b0:      	mov	r1, r9
    f9b4:      	bl	0x11798 <wlxs_config_has_any> @ imm = #0x1ddc
    f9b8:      	cmp	r0, #0
    f9bc:      	bne	0xfb1c <wlxs_compositor_get_views_table+0x564> @ imm = #0x158
    f9c0:      	ldr	r3, [pc, #0x320]        @ 0xfce8 <wlxs_compositor_get_views_table+0x730>
    f9c4:      	mov	r0, r4
    f9c8:      	mov	r2, r6
    f9cc:      	add	r1, pc, r3
    f9d0:      	bl	0x1145c <wlxs_config_get_string> @ imm = #0x1a84
    f9d4:      	subs	r1, r0, #0
    f9d8:      	beq	0xfc70 <wlxs_compositor_get_views_table+0x6b8> @ imm = #0x290
    f9dc:      	ldr	r0, [pc, #0x308]        @ 0xfcec <wlxs_compositor_get_views_table+0x734>
    f9e0:      	mov	r5, #49
    f9e4:      	add	lr, pc, r0
    f9e8:      	ldm	lr, {r0, r1}
    f9ec:      	stm	r8, {r0, r1}
    f9f0:      	mov	r1, r8
    f9f4:      	mov	r0, r4
    f9f8:      	mov	r2, r6
    f9fc:      	bl	0x1145c <wlxs_config_get_string> @ imm = #0x1a58
    fa00:      	subs	r1, r0, #0
    fa04:      	bne	0xfa38 <wlxs_compositor_get_views_table+0x480> @ imm = #0x2c
    fa08:      	mov	r0, r7
    fa0c:      	ldr	r9, [sp, #0x14]
    fa10:      	bl	0xe784 <wlxs_compositor_get_input_group> @ imm = #-0x1294
    fa14:      	mov	r1, r9
    fa18:      	mov	r2, r0
    fa1c:      	mov	r0, r7
    fa20:      	bl	0xeabc <wlxs_compositor_add_ev_device> @ imm = #-0xf6c
    fa24:      	add	r12, r5, #1
    fa28:      	strb	r5, [sp, #0x26]
    fa2c:      	uxtb	r5, r12
    fa30:      	cmp	r5, #59
    fa34:      	bne	0xf9f0 <wlxs_compositor_get_views_table+0x438> @ imm = #-0x4c
    fa38:      	ldr	r1, [pc, #0x2b0]        @ 0xfcf0 <wlxs_compositor_get_views_table+0x738>
    fa3c:      	add	r2, sp, #48
    fa40:      	mov	r0, r4
    fa44:      	ldr	r4, [pc, #0x2a8]        @ 0xfcf4 <wlxs_compositor_get_views_table+0x73c>
    fa48:      	ldr	r9, [pc, #0x2a8]        @ 0xfcf8 <wlxs_compositor_get_views_table+0x740>
    fa4c:      	add	lr, pc, r1
    fa50:      	add	r1, pc, r4
    fa54:      	str	lr, [r2, #-0x14]!
    fa58:      	add	r6, pc, r9
    fa5c:      	bl	0x1145c <wlxs_config_get_string> @ imm = #0x19f8
    fa60:      	ldr	r9, [sp, #0x1c]
    fa64:      	mov	r5, #0
    fa68:      	mov	r4, r9
    fa6c:      	b	0xfa7c <wlxs_compositor_get_views_table+0x4c4> @ imm = #0x8
    fa70:      	cmp	r5, #64
    fa74:      	beq	0xfc04 <wlxs_compositor_get_views_table+0x64c> @ imm = #0x188
    fa78:      	add	r4, r0, #1
    fa7c:      	mov	r0, r4
    fa80:      	mov	r1, r6
    fa84:      	bl	0xca7c <strcspn@plt>    @ imm = #-0x3010
    fa88:      	add	r5, r5, #1
    fa8c:      	ldrb	r2, [r4, r0]
    fa90:      	add	r0, r4, r0
    fa94:      	cmp	r2, #0
    fa98:      	bne	0xfa70 <wlxs_compositor_get_views_table+0x4b8> @ imm = #-0x30
    fa9c:      	lsl	r6, r5, #2
    faa0:      	mov	r0, r9
    faa4:      	ldr	r3, [pc, #0x250]        @ 0xfcfc <wlxs_compositor_get_views_table+0x744>
    faa8:      	mov	r4, #0
    faac:      	add	r9, pc, r3
    fab0:      	bl	0xc7d0 <strlen@plt>     @ imm = #-0x32e8
    fab4:      	ldr	r1, [pc, #0x244]        @ 0xfd00 <wlxs_compositor_get_views_table+0x748>
    fab8:      	movw	r2, #0x32d
    fabc:      	add	r1, pc, r1
    fac0:      	add	r0, r0, r6
    fac4:      	add	r0, r0, #1
    fac8:      	bl	0x1eb90 <wmalloc_real>  @ imm = #0xf0c0
    facc:      	ldr	r1, [sp, #0x1c]
    fad0:      	mov	r2, r0
    fad4:      	add	r0, r0, r6
    fad8:      	str	r2, [r7, #0xc0]
    fadc:      	bl	0xc860 <strcpy@plt>     @ imm = #-0x3284
    fae0:      	ldr	r6, [r7, #0xc0]
    fae4:      	str	r0, [sp, #0x20]
    fae8:      	mov	r0, r8
    faec:      	mov	r1, r9
    faf0:      	bl	0xc524 <__strsep_g@plt> @ imm = #-0x35d4
    faf4:      	str	r0, [r6, r4, lsl #2]
    faf8:      	ldr	r6, [r7, #0xc0]
    fafc:      	ldr	r12, [r6, r4, lsl #2]
    fb00:      	cmp	r12, #0
    fb04:      	beq	0xfc90 <wlxs_compositor_get_views_table+0x6d8> @ imm = #0x184
    fb08:      	add	r4, r4, #1
    fb0c:      	cmp	r4, r5
    fb10:      	blt	0xfae8 <wlxs_compositor_get_views_table+0x530> @ imm = #-0x30
    fb14:      	add	sp, sp, #52
    fb18:      	pop	{r4, r5, r6, r7, r8, r9, pc}
    fb1c:      	ldr	r3, [pc, #0x1e0]        @ 0xfd04 <wlxs_compositor_get_views_table+0x74c>
    fb20:      	mov	r1, r9
    fb24:      	mov	r0, r4
    fb28:      	mov	r2, r7
    fb2c:      	add	r3, pc, r3
    fb30:      	bl	0x1189c <wlxs_config_has_any+0x104> @ imm = #0x1d64
    fb34:      	b	0xfa38 <wlxs_compositor_get_views_table+0x480> @ imm = #-0x104
    fb38:      	mov	r0, r7
    fb3c:      	ldr	r1, [sp, #0x14]
    fb40:      	bl	0xec20 <wlxs_compositor_ignore_ev_device> @ imm = #-0xf28
    fb44:      	add	r8, sp, #32
    fb48:      	b	0xf9a4 <wlxs_compositor_get_views_table+0x3ec> @ imm = #-0x1ac
    fb4c:      	ldr	r2, [pc, #0x1b4]        @ 0xfd08 <wlxs_compositor_get_views_table+0x750>
    fb50:      	mov	r0, r4
    fb54:      	add	r1, pc, r2
    fb58:      	add	r2, sp, #8
    fb5c:      	bl	0x11528 <wlxs_config_get_int> @ imm = #0x19c4
    fb60:      	cmp	r0, #0
    fb64:      	beq	0xfc48 <wlxs_compositor_get_views_table+0x690> @ imm = #0xdc
    fb68:      	ldr	lr, [pc, #0x19c]        @ 0xfd0c <wlxs_compositor_get_views_table+0x754>
    fb6c:      	mov	r0, #0
    fb70:      	ldr	r2, [sp, #0x10]
    fb74:      	add	r1, pc, lr
    fb78:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0xed20
    fb7c:      	mov	r3, #0
    fb80:      	mov	r12, r3
    fb84:      	str	r3, [sp, #0xc]
    fb88:      	str	r3, [sp, #0x8]
    fb8c:      	ldr	r2, [sp, #0x10]
    fb90:      	mov	r3, r5
    fb94:      	str	r12, [sp]
    fb98:      	mov	r0, r7
    fb9c:      	mov	r1, #2
    fba0:      	bl	0xf5fc <wlxs_compositor_get_views_table+0x44> @ imm = #-0x5ac
    fba4:      	b	0xf8c4 <wlxs_compositor_get_views_table+0x30c> @ imm = #-0x2e8
    fba8:      	ldr	lr, [pc, #0x160]        @ 0xfd10 <wlxs_compositor_get_views_table+0x758>
    fbac:      	mov	r0, r4
    fbb0:      	add	r2, sp, #8
    fbb4:      	add	r1, pc, lr
    fbb8:      	bl	0x11528 <wlxs_config_get_int> @ imm = #0x1968
    fbbc:      	cmp	r0, #0
    fbc0:      	beq	0xfc20 <wlxs_compositor_get_views_table+0x668> @ imm = #0x58
    fbc4:      	ldr	r1, [pc, #0x148]        @ 0xfd14 <wlxs_compositor_get_views_table+0x75c>
    fbc8:      	mov	r6, #0
    fbcc:      	mov	r0, #0
    fbd0:      	ldr	r2, [sp, #0x10]
    fbd4:      	add	r1, pc, r1
    fbd8:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0xecc0
    fbdc:      	mov	r0, r6
    fbe0:      	str	r6, [sp, #0xc]
    fbe4:      	str	r6, [sp, #0x8]
    fbe8:      	str	r0, [sp]
    fbec:      	mov	r3, r5
    fbf0:      	ldr	r2, [sp, #0x10]
    fbf4:      	mov	r0, r7
    fbf8:      	mov	r1, #1
    fbfc:      	bl	0xf5fc <wlxs_compositor_get_views_table+0x44> @ imm = #-0x608
    fc00:      	b	0xf8a8 <wlxs_compositor_get_views_table+0x2f0> @ imm = #-0x360
    fc04:      	ldr	r12, [pc, #0x10c]       @ 0xfd18 <wlxs_compositor_get_views_table+0x760>
    fc08:      	mov	r0, #1
    fc0c:      	mov	r6, #256
    fc10:      	add	r1, pc, r12
    fc14:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0xec84
    fc18:      	ldr	r0, [sp, #0x1c]
    fc1c:      	b	0xfaa4 <wlxs_compositor_get_views_table+0x4ec> @ imm = #-0x180
    fc20:      	ldr	r3, [pc, #0xf4]         @ 0xfd1c <wlxs_compositor_get_views_table+0x764>
    fc24:      	mov	r0, r4
    fc28:      	add	r2, sp, #12
    fc2c:      	add	r1, pc, r3
    fc30:      	bl	0x11528 <wlxs_config_get_int> @ imm = #0x18f0
    fc34:      	cmp	r0, #0
    fc38:      	bne	0xfbc4 <wlxs_compositor_get_views_table+0x60c> @ imm = #-0x7c
    fc3c:      	ldr	r5, [sp, #0x8]
    fc40:      	ldr	r0, [sp, #0xc]
    fc44:      	b	0xfbe8 <wlxs_compositor_get_views_table+0x630> @ imm = #-0x64
    fc48:      	ldr	r9, [pc, #0xd0]         @ 0xfd20 <wlxs_compositor_get_views_table+0x768>
    fc4c:      	mov	r0, r4
    fc50:      	add	r2, sp, #12
    fc54:      	add	r1, pc, r9
    fc58:      	bl	0x11528 <wlxs_config_get_int> @ imm = #0x18c8
    fc5c:      	cmp	r0, #0
    fc60:      	bne	0xfb68 <wlxs_compositor_get_views_table+0x5b0> @ imm = #-0x100
    fc64:      	ldr	r5, [sp, #0x8]
    fc68:      	ldr	r12, [sp, #0xc]
    fc6c:      	b	0xfb8c <wlxs_compositor_get_views_table+0x5d4> @ imm = #-0xe8
    fc70:      	mov	r0, r7
    fc74:      	ldr	r6, [sp, #0x14]
    fc78:      	bl	0xe784 <wlxs_compositor_get_input_group> @ imm = #-0x14fc
    fc7c:      	mov	r1, r6
    fc80:      	mov	r2, r0
    fc84:      	mov	r0, r7
    fc88:      	bl	0xeabc <wlxs_compositor_add_ev_device> @ imm = #-0x11d4
    fc8c:      	b	0xfa38 <wlxs_compositor_get_views_table+0x480> @ imm = #-0x25c
    fc90:      	ldr	r7, [pc, #0x8c]         @ 0xfd24 <wlxs_compositor_get_views_table+0x76c>
    fc94:      	movw	r2, #0x339
    fc98:      	ldr	lr, [pc, #0x88]         @ 0xfd28 <wlxs_compositor_get_views_table+0x770>
    fc9c:      	ldr	r5, [pc, #0x88]         @ 0xfd2c <wlxs_compositor_get_views_table+0x774>
    fca0:      	add	r8, pc, r7
    fca4:      	add	r0, pc, lr
    fca8:      	add	r3, r8, #480
    fcac:      	add	r1, pc, r5
    fcb0:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x35f0
    fcb4:      	andeq	r3, r1, r8, asr r1
    fcb8:      	muleq	r0, r0, r8
    fcbc:      	andeq	pc, r0, r8, ror r8
    fcc0:      	andeq	pc, r0, r0, ror r8
    fcc4:      	andeq	r0, r1, r0, lsl lr
    fcc8:      	andeq	r0, r1, r8, ror #28
    fccc:      	andeq	r0, r1, r0, ror lr
    fcd0:      	andeq	r0, r1, r8, asr lr
    fcd4:      	andeq	r0, r1, r8, ror #28
    fcd8:      	<unknown>
    fcdc:      	andeq	r0, r1, r0, asr lr
    fce0:      	andeq	r0, r1, r12, asr #29
    fce4:      	andeq	r0, r1, r8, ror #27
    fce8:      	andeq	pc, r0, r8, lsl #14
    fcec:      	andeq	pc, r0, r8, ror #13
    fcf0:      	andeq	r2, r1, r12, asr #30
    fcf4:      	andeq	r0, r1, r12, asr #26
    fcf8:      	andeq	r0, r1, r12, asr sp
    fcfc:      	andeq	r0, r1, r8, lsl #26
    fd00:      	andeq	pc, r0, r12, ror #25
    fd04:      	<unknown>
    fd08:      	andeq	r0, r1, r0, lsl #23
    fd0c:      	andeq	r0, r1, r0, ror r11
    fd10:      	strheq	r0, [r1], -r4
    fd14:      	andeq	r0, r1, r0, lsr #21
    fd18:      	andeq	r0, r1, r8, lsr #23
    fd1c:      	andeq	r0, r1, r12, lsl #21
    fd20:      	ldrdeq	r0, r1, [r1], -r4
    fd24:      	<unknown>
    fd28:      	andeq	r0, r1, r4, asr r11
    fd2c:      	<unknown>
    fd30:      	push	{r4, r5, r6, r7, lr}
    fd34:      	subs	r4, r0, #0
    fd38:      	ldr	r6, [pc, #0x154]        @ 0xfe94 <wlxs_compositor_get_views_table+0x8dc>
    fd3c:      	sub	sp, sp, #12
    fd40:      	mov	r5, r1
    fd44:      	mov	r7, r2
    fd48:      	add	r6, pc, r6
    fd4c:      	beq	0xfe70 <wlxs_compositor_get_views_table+0x8b8> @ imm = #0x11c
    fd50:      	mov	r0, #42
    fd54:      	bl	0xc50c <srand@plt>      @ imm = #-0x3850
    fd58:      	ldr	r1, [pc, #0x138]        @ 0xfe98 <wlxs_compositor_get_views_table+0x8e0>
    fd5c:      	ldr	r12, [pc, #0x138]       @ 0xfe9c <wlxs_compositor_get_views_table+0x8e4>
    fd60:      	mov	r2, #1
    fd64:      	mov	r3, r4
    fd68:      	mov	r0, r5
    fd6c:      	add	r12, pc, r12
    fd70:      	ldr	r1, [r6, r1]
    fd74:      	str	r12, [sp]
    fd78:      	bl	0xc89c <wl_global_create@plt> @ imm = #-0x34e4
    fd7c:      	ldr	r1, [pc, #0x11c]        @ 0xfea0 <wlxs_compositor_get_views_table+0x8e8>
    fd80:      	ldr	r0, [pc, #0x11c]        @ 0xfea4 <wlxs_compositor_get_views_table+0x8ec>
    fd84:      	mov	r2, #1
    fd88:      	mov	r3, r4
    fd8c:      	add	r12, pc, r0
    fd90:      	ldr	r1, [r6, r1]
    fd94:      	mov	r0, r5
    fd98:      	str	r12, [sp]
    fd9c:      	bl	0xc89c <wl_global_create@plt> @ imm = #-0x3508
    fda0:      	mov	r0, r4
    fda4:      	str	r5, [r0], #8
    fda8:      	bl	0xc590 <wl_list_init@plt> @ imm = #-0x3820
    fdac:      	add	r0, r4, #16
    fdb0:      	bl	0xc590 <wl_list_init@plt> @ imm = #-0x3828
    fdb4:      	add	r0, r4, #32
    fdb8:      	bl	0xc590 <wl_list_init@plt> @ imm = #-0x3830
    fdbc:      	add	r0, r4, #40
    fdc0:      	bl	0xc590 <wl_list_init@plt> @ imm = #-0x3838
    fdc4:      	add	r0, r4, #52
    fdc8:      	bl	0xc590 <wl_list_init@plt> @ imm = #-0x3840
    fdcc:      	add	r0, r4, #24
    fdd0:      	bl	0xc590 <wl_list_init@plt> @ imm = #-0x3848
    fdd4:      	add	r0, r4, #176
    fdd8:      	bl	0xc590 <wl_list_init@plt> @ imm = #-0x3850
    fddc:      	add	r0, r4, #60
    fde0:      	bl	0xc590 <wl_list_init@plt> @ imm = #-0x3858
    fde4:      	ldr	r12, [pc, #0xbc]        @ 0xfea8 <wlxs_compositor_get_views_table+0x8f0>
    fde8:      	ldr	r2, [pc, #0xbc]         @ 0xfeac <wlxs_compositor_get_views_table+0x8f4>
    fdec:      	mov	r0, #4
    fdf0:      	ldr	r3, [pc, #0xb8]         @ 0xfeb0 <wlxs_compositor_get_views_table+0x8f8>
    fdf4:      	add	r1, pc, r2
    fdf8:      	add	r2, pc, r3
    fdfc:      	add	r3, pc, r12
    fe00:      	bl	0x1dcb8 <ht_init_size>  @ imm = #0xdeb0
    fe04:      	ldr	r1, [pc, #0xa8]         @ 0xfeb4 <wlxs_compositor_get_views_table+0x8fc>
    fe08:      	ldr	r2, [pc, #0xa8]         @ 0xfeb8 <wlxs_compositor_get_views_table+0x900>
    fe0c:      	mov	r3, #0
    fe10:      	add	r2, pc, r2
    fe14:      	str	r0, [r4, #0x44]
    fe18:      	mov	r0, #4
    fe1c:      	ldr	r1, [r6, r1]
    fe20:      	bl	0x1dcb8 <ht_init_size>  @ imm = #0xde90
    fe24:      	str	r0, [r4, #0xb8]
    fe28:      	add	r0, r4, #160
    fe2c:      	bl	0x13784 <wlxs_load_image+0xe1c> @ imm = #0x3950
    fe30:      	mov	r0, r5
    fe34:      	bl	0x192f0 <wlxs_shell_install_plugin+0x44> @ imm = #0x94b4
    fe38:      	str	r0, [r4, #0x4]
    fe3c:      	mov	r0, r5
    fe40:      	bl	0xc998 <wl_display_init_shm@plt> @ imm = #-0x34b0
    fe44:      	cmp	r0, #0
    fe48:      	beq	0xfe5c <wlxs_compositor_get_views_table+0x8a4> @ imm = #0xc
    fe4c:      	ldr	lr, [pc, #0x68]         @ 0xfebc <wlxs_compositor_get_views_table+0x904>
    fe50:      	mov	r0, #0
    fe54:      	add	r1, pc, lr
    fe58:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0xea40
    fe5c:      	mov	r0, r4
    fe60:      	mov	r1, r7
    fe64:      	add	sp, sp, #12
    fe68:      	pop	{r4, r5, r6, r7, lr}
    fe6c:      	b	0xf828 <wlxs_compositor_get_views_table+0x270> @ imm = #-0x64c
    fe70:      	ldr	r4, [pc, #0x48]         @ 0xfec0 <wlxs_compositor_get_views_table+0x908>
    fe74:      	mov	r2, #728
    fe78:      	ldr	r7, [pc, #0x44]         @ 0xfec4 <wlxs_compositor_get_views_table+0x90c>
    fe7c:      	ldr	r6, [pc, #0x44]         @ 0xfec8 <wlxs_compositor_get_views_table+0x910>
    fe80:      	add	r5, pc, r4
    fe84:      	add	r0, pc, r7
    fe88:      	add	r3, r5, #512
    fe8c:      	add	r1, pc, r6
    fe90:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x37d0
    fe94:      	ldrdeq	r11, r12, [r1], -r12
    fe98:      	andeq	r0, r0, r4, ror r2
    fe9c:      	andeq	r1, r0, r8, ror #3
    fea0:      	andeq	r0, r0, r4, lsl #5
    fea4:      	<unknown>
    fea8:      	<unknown>
    feac:      	<unknown>
    feb0:      	<unknown>
    feb4:      	andeq	r0, r0, r0, ror r2
    feb8:      	<unknown>
    febc:      	ldrdeq	r0, r1, [r1], -r8
    fec0:      	andeq	pc, r0, r8, lsl r6
    fec4:      	muleq	r1, r8, r11
    fec8:      	andeq	pc, r0, r12, lsl r9
    fecc:      	push	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
    fed0:      	sub	sp, sp, #4352
    fed4:      	sub	sp, sp, #36
    fed8:      	mov	r6, r1
    fedc:      	ldr	r1, [pc, #0x3ac]        @ 0x10290 <wlxs_compositor_get_views_table+0xcd8>
    fee0:      	add	r7, sp, #288
    fee4:      	ldr	r3, [pc, #0x3a8]        @ 0x10294 <wlxs_compositor_get_views_table+0xcdc>
    fee8:      	add	r5, sp, #32
    feec:      	mov	r9, r2
    fef0:      	mov	r10, r0
    fef4:      	add	r1, pc, r1
    fef8:      	mov	r0, r2
    fefc:      	sub	r2, r5, #8
    ff00:      	add	r4, pc, r3
    ff04:      	str	r4, [r7, #-0x108]
    ff08:      	bl	0x1145c <wlxs_config_get_string> @ imm = #0x154c
    ff0c:      	cmn	r0, #1
    ff10:      	ldr	r0, [r7, #-0x108]
    ff14:      	beq	0x1015c <wlxs_compositor_get_views_table+0xba4> @ imm = #0x240
    ff18:      	bl	0xc7d0 <strlen@plt>     @ imm = #-0x3750
    ff1c:      	movw	r2, #0x3e2
    ff20:      	mov	r4, #47
    ff24:      	mov	r8, r0
    ff28:      	ldr	r0, [pc, #0x368]        @ 0x10298 <wlxs_compositor_get_views_table+0xce0>
    ff2c:      	add	r1, pc, r0
    ff30:      	add	r0, r8, #2
    ff34:      	bl	0x1eb90 <wmalloc_real>  @ imm = #0xec54
    ff38:      	mov	r2, r8
    ff3c:      	ldr	r1, [r7, #-0x108]
    ff40:      	mov	r11, r0
    ff44:      	bl	0xc5d8 <strncpy@plt>    @ imm = #-0x3974
    ff48:      	mov	r12, r11
    ff4c:      	mov	r3, r11
    ff50:      	mov	r2, #0
    ff54:      	strb	r4, [r12, r8]!
    ff58:      	str	r11, [r7, #-0x108]
    ff5c:      	strb	r2, [r12, #0x1]
    ff60:      	ldr	lr, [pc, #0x334]        @ 0x1029c <wlxs_compositor_get_views_table+0xce4>
    ff64:      	mov	r0, r7
    ff68:      	ldr	r12, [pc, #0x330]       @ 0x102a0 <wlxs_compositor_get_views_table+0xce8>
    ff6c:      	ldr	r1, [pc, #0x330]        @ 0x102a4 <wlxs_compositor_get_views_table+0xcec>
    ff70:      	add	r8, pc, lr
    ff74:      	add	r2, pc, r12
    ff78:      	str	r8, [sp]
    ff7c:      	add	r11, pc, r1
    ff80:      	str	r6, [sp, #0x4]
    ff84:      	mov	r1, #4096
    ff88:      	str	r11, [sp, #0x8]
    ff8c:      	bl	0xca70 <snprintf@plt>   @ imm = #-0x3524
    ff90:      	mov	r0, r7
    ff94:      	mov	r1, #1
    ff98:      	bl	0xc6ec <dlopen@plt>     @ imm = #-0x38b4
    ff9c:      	subs	r8, r0, #0
    ffa0:      	beq	0x101b8 <wlxs_compositor_get_views_table+0xc00> @ imm = #0x210
    ffa4:      	ldr	r3, [pc, #0x2fc]        @ 0x102a8 <wlxs_compositor_get_views_table+0xcf0>
    ffa8:      	mov	r0, r5
    ffac:      	mov	r1, #256
    ffb0:      	add	r2, pc, r3
    ffb4:      	mov	r3, r6
    ffb8:      	bl	0xca70 <snprintf@plt>   @ imm = #-0x3550
    ffbc:      	ldrb	r4, [r7, #-0x100]
    ffc0:      	cmp	r4, #0
    ffc4:      	beq	0xfff4 <wlxs_compositor_get_views_table+0xa3c> @ imm = #0x28
    ffc8:      	bl	0xc8cc <__ctype_b_loc@plt> @ imm = #-0x3704
    ffcc:      	sub	r1, r5, #1
    ffd0:      	ldr	r0, [r0]
    ffd4:      	lsl	r2, r4, #1
    ffd8:      	ldrh	lr, [r0, r2]
    ffdc:      	tst	lr, #8
    ffe0:      	moveq	r4, #95
    ffe4:      	strb	r4, [r1, #0x1]!
    ffe8:      	ldrb	r4, [r1, #0x1]
    ffec:      	cmp	r4, #0
    fff0:      	bne	0xffd4 <wlxs_compositor_get_views_table+0xa1c> @ imm = #-0x24
    fff4:      	mov	r0, r8
    fff8:      	mov	r1, r5
    fffc:      	bl	0xcb0c <dlsym@plt>      @ imm = #-0x34f8
   10000:      	subs	r4, r0, #0
   10004:      	beq	0x101dc <wlxs_compositor_get_views_table+0xc24> @ imm = #0x1d0
   10008:      	ldr	r11, [pc, #0x29c]       @ 0x102ac <wlxs_compositor_get_views_table+0xcf4>
   1000c:      	mov	r2, #5
   10010:      	ldr	r12, [r4]
   10014:      	add	r11, pc, r11
   10018:      	mov	r0, r12
   1001c:      	mov	r1, r11
   10020:      	str	r12, [sp, #0x14]
   10024:      	bl	0xca88 <strncmp@plt>    @ imm = #-0x35a4
   10028:      	ldr	r3, [sp, #0x14]
   1002c:      	cmp	r0, #0
   10030:      	bne	0x10124 <wlxs_compositor_get_views_table+0xb6c> @ imm = #0xec
   10034:      	ldr	r3, [pc, #0x274]        @ 0x102b0 <wlxs_compositor_get_views_table+0xcf8>
   10038:      	mov	r0, r9
   1003c:      	add	r1, pc, r3
   10040:      	bl	0x116f0 <wlxs_config_get_flag> @ imm = #0x16a8
   10044:      	cmp	r0, #0
   10048:      	bne	0x1016c <wlxs_compositor_get_views_table+0xbb4> @ imm = #0x11c
   1004c:      	ldr	r0, [pc, #0x260]        @ 0x102b4 <wlxs_compositor_get_views_table+0xcfc>
   10050:      	add	lr, pc, r0
   10054:      	ldm	lr, {r0, r1}
   10058:      	strh	r1, [r5, #4]
   1005c:      	str	r0, [r5]
   10060:      	bl	0xc8cc <__ctype_b_loc@plt> @ imm = #-0x379c
   10064:      	ldrb	r11, [r6]
   10068:      	ldrb	r3, [r6, #0x1]
   1006c:      	lsl	r12, r11, #1
   10070:      	ldr	r1, [r0]
   10074:      	mov	r0, #6
   10078:      	ldrh	r4, [r1, r12]
   1007c:      	tst	r4, #1024
   10080:      	moveq	r11, #95
   10084:      	cmp	r3, #0
   10088:      	strb	r11, [r7, #-0xfb]
   1008c:      	beq	0x100b8 <wlxs_compositor_get_views_table+0xb00> @ imm = #0x24
   10090:      	lsl	r2, r3, #1
   10094:      	ldrh	lr, [r1, r2]
   10098:      	tst	lr, #8
   1009c:      	moveq	r3, #95
   100a0:      	strb	r3, [r5, r0]
   100a4:      	add	r0, r0, #1
   100a8:      	add	r3, r6, r0
   100ac:      	ldrb	r3, [r3, #-0x5]
   100b0:      	cmp	r3, #0
   100b4:      	bne	0x10090 <wlxs_compositor_get_views_table+0xad8> @ imm = #-0x2c
   100b8:      	ldr	r11, [pc, #0x1f8]       @ 0x102b8 <wlxs_compositor_get_views_table+0xd00>
   100bc:      	mov	r2, #13
   100c0:      	add	r0, r5, r0
   100c4:      	add	r1, pc, r11
   100c8:      	bl	0xc7f4 <memcpy@plt>     @ imm = #-0x38dc
   100cc:      	mov	r0, r8
   100d0:      	mov	r1, r5
   100d4:      	bl	0xcb0c <dlsym@plt>      @ imm = #-0x35d0
   100d8:      	subs	r11, r0, #0
   100dc:      	beq	0x10228 <wlxs_compositor_get_views_table+0xc70> @ imm = #0x144
   100e0:      	mov	r0, r10
   100e4:      	mov	r1, r9
   100e8:      	blx	r11
   100ec:      	subs	r4, r0, #0
   100f0:      	beq	0x101f4 <wlxs_compositor_get_views_table+0xc3c> @ imm = #0xfc
   100f4:      	ldr	r0, [r10, #0x34]
   100f8:      	add	r1, r4, #8
   100fc:      	bl	0xc86c <wl_list_insert@plt> @ imm = #-0x3898
   10100:      	str	r8, [r4, #0x10]
   10104:      	mov	r0, r6
   10108:      	bl	0xcad0 <__strdup@plt>   @ imm = #-0x3640
   1010c:      	str	r0, [r4, #0x4]
   10110:      	ldr	r0, [r7, #-0x108]
   10114:      	bl	0xc728 <free@plt>       @ imm = #-0x39f4
   10118:      	add	sp, sp, #4352
   1011c:      	add	sp, sp, #36
   10120:      	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}
   10124:      	ldr	r1, [pc, #0x190]        @ 0x102bc <wlxs_compositor_get_views_table+0xd04>
   10128:      	mov	r2, r6
   1012c:      	ldr	r4, [pc, #0x18c]        @ 0x102c0 <wlxs_compositor_get_views_table+0xd08>
   10130:      	mov	r0, #0
   10134:      	str	r11, [sp]
   10138:      	add	r1, pc, r1
   1013c:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0xe75c
   10140:      	mov	r2, r6
   10144:      	mov	r0, #0
   10148:      	add	r1, pc, r4
   1014c:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0xe74c
   10150:      	mov	r0, r8
   10154:      	bl	0xc650 <dlclose@plt>    @ imm = #-0x3b0c
   10158:      	b	0x10110 <wlxs_compositor_get_views_table+0xb58> @ imm = #-0x50
   1015c:      	bl	0xcad0 <__strdup@plt>   @ imm = #-0x3694
   10160:      	mov	r3, r0
   10164:      	str	r0, [r7, #-0x108]
   10168:      	b	0xff60 <wlxs_compositor_get_views_table+0x9a8> @ imm = #-0x210
   1016c:      	ldr	r9, [pc, #0x150]        @ 0x102c4 <wlxs_compositor_get_views_table+0xd0c>
   10170:      	mov	r1, r6
   10174:      	ldm	r4, {r2, r3}
   10178:      	add	r0, pc, r9
   1017c:      	ldr	r5, [pc, #0x144]        @ 0x102c8 <wlxs_compositor_get_views_table+0xd10>
   10180:      	bl	0xc878 <printf@plt>     @ imm = #-0x3910
   10184:      	ldr	r10, [r4, #0x8]
   10188:      	add	r6, pc, r5
   1018c:      	ldr	r1, [r10]
   10190:      	cmp	r1, #0
   10194:      	beq	0x101ac <wlxs_compositor_get_views_table+0xbf4> @ imm = #0x10
   10198:      	mov	r0, r6
   1019c:      	bl	0xc878 <printf@plt>     @ imm = #-0x392c
   101a0:      	ldr	r1, [r10, #0x4]!
   101a4:      	cmp	r1, #0
   101a8:      	bne	0x10198 <wlxs_compositor_get_views_table+0xbe0> @ imm = #-0x18
   101ac:      	mov	r0, r8
   101b0:      	bl	0xc650 <dlclose@plt>    @ imm = #-0x3b68
   101b4:      	b	0x10110 <wlxs_compositor_get_views_table+0xb58> @ imm = #-0xac
   101b8:      	bl	0xc938 <dlerror@plt>    @ imm = #-0x3888
   101bc:      	ldr	r5, [pc, #0x108]        @ 0x102cc <wlxs_compositor_get_views_table+0xd14>
   101c0:      	mov	r2, r6
   101c4:      	mov	r3, r7
   101c8:      	add	r1, pc, r5
   101cc:      	str	r0, [sp]
   101d0:      	mov	r0, r8
   101d4:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0xe6c4
   101d8:      	b	0x10110 <wlxs_compositor_get_views_table+0xb58> @ imm = #-0xd0
   101dc:      	ldr	r2, [pc, #0xec]         @ 0x102d0 <wlxs_compositor_get_views_table+0xd18>
   101e0:      	mov	r0, #1
   101e4:      	add	r1, pc, r2
   101e8:      	mov	r2, r5
   101ec:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0xe6ac
   101f0:      	b	0x1004c <wlxs_compositor_get_views_table+0xa94> @ imm = #-0x1ac
   101f4:      	mov	r0, r9
   101f8:      	ldr	r9, [pc, #0xd4]         @ 0x102d4 <wlxs_compositor_get_views_table+0xd1c>
   101fc:      	sub	r2, r5, #4
   10200:      	add	r1, pc, r9
   10204:      	bl	0x11528 <wlxs_config_get_int> @ imm = #0x131c
   10208:      	cmp	r0, #0
   1020c:      	beq	0x10110 <wlxs_compositor_get_views_table+0xb58> @ imm = #-0x104
   10210:      	ldr	r10, [pc, #0xc0]        @ 0x102d8 <wlxs_compositor_get_views_table+0xd20>
   10214:      	mov	r0, r4
   10218:      	mov	r2, r6
   1021c:      	add	r1, pc, r10
   10220:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0xe678
   10224:      	b	0x10110 <wlxs_compositor_get_views_table+0xb58> @ imm = #-0x11c
   10228:      	ldr	r12, [pc, #0xac]        @ 0x102dc <wlxs_compositor_get_views_table+0xd24>
   1022c:      	mov	r2, r6
   10230:      	mov	r3, r7
   10234:      	add	r1, pc, r12
   10238:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0xe660
   1023c:      	ldr	r1, [pc, #0x9c]         @ 0x102e0 <wlxs_compositor_get_views_table+0xd28>
   10240:      	mov	lr, r5
   10244:      	add	r4, pc, r1
   10248:      	ldm	r4!, {r0, r1, r2, r3}
   1024c:      	stm	lr!, {r0, r1, r2, r3}
   10250:      	ldm	r4, {r0, r1, r2}
   10254:      	stm	lr, {r0, r1, r2}
   10258:      	mov	r0, r8
   1025c:      	mov	r1, r5
   10260:      	bl	0xcb0c <dlsym@plt>      @ imm = #-0x375c
   10264:      	subs	r11, r0, #0
   10268:      	bne	0x100e0 <wlxs_compositor_get_views_table+0xb28> @ imm = #-0x190
   1026c:      	bl	0xc938 <dlerror@plt>    @ imm = #-0x393c
   10270:      	ldr	r8, [pc, #0x6c]         @ 0x102e4 <wlxs_compositor_get_views_table+0xd2c>
   10274:      	mov	r2, r6
   10278:      	mov	r3, r5
   1027c:      	add	r1, pc, r8
   10280:      	str	r0, [sp]
   10284:      	mov	r0, r11
   10288:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0xe610
   1028c:      	b	0x10110 <wlxs_compositor_get_views_table+0xb58> @ imm = #-0x184
   10290:      	andeq	pc, r0, r0, asr #4
   10294:      	muleq	r1, r8, r10
   10298:      	andeq	pc, r0, r12, ror r8
   1029c:      	andeq	r0, r1, r0, ror #17
   102a0:      	ldrdeq	r0, r1, [r1], -r0
   102a4:      	andeq	r0, r1, r0, ror #17
   102a8:      	andeq	r0, r1, r12, asr #17
   102ac:      	andeq	pc, r0, r4, lsr r1
   102b0:      	andeq	pc, r0, r8, lsl #5
   102b4:      	andeq	r0, r1, r4, lsr #17
   102b8:      	andeq	r0, r1, r8, lsr r8
   102bc:      	andeq	r0, r1, r4, ror #14
   102c0:      	andeq	r0, r1, r0, lsl #15
   102c4:      	andeq	r0, r1, r4, ror #14
   102c8:      	andeq	r0, r1, r4, ror #14
   102cc:      	muleq	r1, r8, r6
   102d0:      	andeq	r0, r1, r12, lsr #13
   102d4:      	andeq	pc, r0, r4, asr #1
   102d8:      	andeq	r0, r1, r12, asr #14
   102dc:      	ldrdeq	r0, r1, [r1], -r8
   102e0:      	andeq	r0, r1, r8, lsl #14
   102e4:      	andeq	r0, r1, r12, lsl #14
   102e8:      	push	{r4, r5, lr}
   102ec:      	mov	r5, r1
   102f0:      	sub	sp, sp, #28
   102f4:      	mov	r4, r0
   102f8:      	bl	0xe554 <_start+0x1638>  @ imm = #-0x1dac
   102fc:      	rsb	r3, r5, r5, lsl #3
   10300:      	cmp	r5, #2
   10304:      	add	r1, r4, r3, lsl #2
   10308:      	add	r4, r1, #72
   1030c:      	bhi	0x103a8 <wlxs_compositor_get_views_table+0xdf0> @ imm = #0x94
   10310:      	ldr	r12, [r4, #0x14]
   10314:      	cmp	r12, #0
   10318:      	beq	0x10394 <wlxs_compositor_get_views_table+0xddc> @ imm = #0x74
   1031c:      	ldr	r5, [r4, #0x18]
   10320:      	cmp	r5, #0
   10324:      	beq	0x10334 <wlxs_compositor_get_views_table+0xd7c> @ imm = #0x8
   10328:      	mov	r0, r4
   1032c:      	add	sp, sp, #28
   10330:      	pop	{r4, r5, pc}
   10334:      	cmp	r0, #0
   10338:      	beq	0x103a0 <wlxs_compositor_get_views_table+0xde8> @ imm = #0x60
   1033c:      	ldr	r1, [r4, #0x8]
   10340:      	mov	r3, r5
   10344:      	ldr	r2, [r4, #0xc]
   10348:      	str	r5, [sp]
   1034c:      	bl	0x146e4 <wlxs_output_create_buffer> @ imm = #0x4390
   10350:      	cmp	r0, #0
   10354:      	beq	0x10394 <wlxs_compositor_get_views_table+0xddc> @ imm = #0x38
   10358:      	bl	0x1424c <wlxs_buffer_ref> @ imm = #0x3eec
   1035c:      	mov	r1, r5
   10360:      	mov	r2, r5
   10364:      	mov	r3, r5
   10368:      	str	r0, [r4, #0x18]
   1036c:      	str	r5, [sp]
   10370:      	ldr	r12, [r4, #0x8]
   10374:      	str	r12, [sp, #0x4]
   10378:      	ldr	r5, [r4, #0xc]
   1037c:      	str	r5, [sp, #0x8]
   10380:      	ldr	r12, [r4, #0x10]
   10384:      	str	r12, [sp, #0xc]
   10388:      	ldr	r5, [r4, #0x14]
   1038c:      	str	r5, [sp, #0x10]
   10390:      	bl	0x149c8 <wlxs_buffer_load> @ imm = #0x4630
   10394:      	ldr	r0, [r4, #0x18]
   10398:      	cmp	r0, #0
   1039c:      	bne	0x10328 <wlxs_compositor_get_views_table+0xd70> @ imm = #-0x7c
   103a0:      	mov	r0, #0
   103a4:      	b	0x1032c <wlxs_compositor_get_views_table+0xd74> @ imm = #-0x80
   103a8:      	ldr	lr, [pc, #0x1c]         @ 0x103cc <wlxs_compositor_get_views_table+0xe14>
   103ac:      	movw	r2, #0x42d
   103b0:      	ldr	r1, [pc, #0x18]         @ 0x103d0 <wlxs_compositor_get_views_table+0xe18>
   103b4:      	ldr	r4, [pc, #0x18]         @ 0x103d4 <wlxs_compositor_get_views_table+0xe1c>
   103b8:      	add	r3, pc, lr
   103bc:      	add	r0, pc, r1
   103c0:      	add	r3, r3, #528
   103c4:      	add	r1, pc, r4
   103c8:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x3d08
   103cc:      	andeq	pc, r0, r0, ror #1
   103d0:      	strdeq	r0, r1, [r1], -r0
   103d4:      	andeq	pc, r0, r4, ror #7

000103d8 <wlxs_is_client_allowed>:
   103d8:      	cmp	r0, #0
   103dc:      	push	{r4, r5, lr}
   103e0:      	mov	r4, r1
   103e4:      	sub	sp, sp, #12
   103e8:      	beq	0x1048c <wlxs_is_client_allowed+0xb4> @ imm = #0x9c
   103ec:      	add	r2, sp, #8
   103f0:      	mov	r12, #0
   103f4:      	mov	r3, sp
   103f8:      	mov	r1, r12
   103fc:      	str	r12, [r2, #-0x4]!
   10400:      	str	r12, [sp]
   10404:      	bl	0xc9b0 <wl_client_get_credentials@plt> @ imm = #-0x3a5c
   10408:      	ldr	r3, [sp, #0x4]
   1040c:      	cmp	r3, #0
   10410:      	bne	0x10420 <wlxs_is_client_allowed+0x48> @ imm = #0x8
   10414:      	mov	r0, #1
   10418:      	add	sp, sp, #12
   1041c:      	pop	{r4, r5, pc}
   10420:      	mov	r0, r4
   10424:      	bl	0xc950 <getgrgid@plt>   @ imm = #-0x3adc
   10428:      	subs	r5, r0, #0
   1042c:      	beq	0x10480 <wlxs_is_client_allowed+0xa8> @ imm = #0x4c
   10430:      	ldr	r2, [r5, #0x8]
   10434:      	ldr	r0, [sp]
   10438:      	cmp	r2, r0
   1043c:      	beq	0x10414 <wlxs_is_client_allowed+0x3c> @ imm = #-0x30
   10440:      	ldr	r0, [sp, #0x4]
   10444:      	bl	0xc80c <getpwuid@plt>   @ imm = #-0x3c40
   10448:      	subs	r1, r0, #0
   1044c:      	beq	0x10480 <wlxs_is_client_allowed+0xa8> @ imm = #0x2c
   10450:      	ldr	r4, [r5, #0xc]
   10454:      	ldr	r0, [r4]
   10458:      	cmp	r0, #0
   1045c:      	beq	0x10480 <wlxs_is_client_allowed+0xa8> @ imm = #0x1c
   10460:      	ldr	r5, [r1]
   10464:      	mov	r1, r5
   10468:      	bl	0xcaf4 <strcmp@plt>     @ imm = #-0x397c
   1046c:      	cmp	r0, #0
   10470:      	beq	0x10414 <wlxs_is_client_allowed+0x3c> @ imm = #-0x64
   10474:      	ldr	r0, [r4, #0x4]!
   10478:      	cmp	r0, #0
   1047c:      	bne	0x10464 <wlxs_is_client_allowed+0x8c> @ imm = #-0x20
   10480:      	mov	r0, #0
   10484:      	add	sp, sp, #12
   10488:      	pop	{r4, r5, pc}
   1048c:      	ldr	lr, [pc, #0x1c]         @ 0x104b0 <wlxs_is_client_allowed+0xd8>
   10490:      	movw	r2, #0x43f
   10494:      	ldr	r3, [pc, #0x18]         @ 0x104b4 <wlxs_is_client_allowed+0xdc>
   10498:      	ldr	r1, [pc, #0x18]         @ 0x104b8 <wlxs_is_client_allowed+0xe0>
   1049c:      	add	r12, pc, lr
   104a0:      	add	r0, pc, r3
   104a4:      	add	r3, r12, #548
   104a8:      	add	r1, pc, r1
   104ac:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x3dec
   104b0:      	strdeq	lr, pc, [r0], -r12
   104b4:      	andeq	r0, r1, r12, lsl #10
   104b8:      	andeq	pc, r0, r0, lsl #6

000104bc <wlxs_pick_surface>:
   104bc:      	push	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
   104c0:      	cmp	r0, #0
   104c4:      	sub	sp, sp, #44
   104c8:      	mov	r6, r1
   104cc:      	mov	r5, r2
   104d0:      	str	r3, [sp, #0x14]
   104d4:      	beq	0x106a0 <wlxs_pick_surface+0x1e4> @ imm = #0x1c4
   104d8:      	cmp	r2, #0
   104dc:      	cmpne	r1, #0
   104e0:      	movne	r3, #0
   104e4:      	moveq	r3, #1
   104e8:      	beq	0x10664 <wlxs_pick_surface+0x1a8> @ imm = #0x174
   104ec:      	ldr	r2, [sp, #0x14]
   104f0:      	cmp	r2, #0
   104f4:      	beq	0x10640 <wlxs_pick_surface+0x184> @ imm = #0x144
   104f8:      	ldr	r1, [sp, #0x14]
   104fc:      	str	r3, [r1]
   10500:      	ldr	r8, [r0, #0x20]
   10504:      	cmp	r8, #0
   10508:      	beq	0x10688 <wlxs_pick_surface+0x1cc> @ imm = #0x178
   1050c:      	add	r7, r0, #32
   10510:      	sub	r4, r8, #12
   10514:      	cmp	r7, r8
   10518:      	beq	0x1061c <wlxs_pick_surface+0x160> @ imm = #0xfc
   1051c:      	add	r0, sp, #32
   10520:      	add	r9, sp, #36
   10524:      	add	r11, sp, #24
   10528:      	add	r10, sp, #28
   1052c:      	str	r0, [sp, #0xc]
   10530:      	str	r9, [sp, #0x10]
   10534:      	b	0x10550 <wlxs_pick_surface+0x94> @ imm = #0x14
   10538:      	ldr	r4, [r4, #0xc]
   1053c:      	cmp	r4, #0
   10540:      	beq	0x10628 <wlxs_pick_surface+0x16c> @ imm = #0xe0
   10544:      	cmp	r7, r4
   10548:      	sub	r4, r4, #12
   1054c:      	beq	0x1061c <wlxs_pick_surface+0x160> @ imm = #0xc8
   10550:      	ldr	r12, [r4, #0xf0]
   10554:      	ldr	r2, [r6]
   10558:      	ldr	r3, [r5]
   1055c:      	cmp	r12, #0
   10560:      	str	r2, [sp, #0x18]
   10564:      	str	r3, [sp, #0x1c]
   10568:      	beq	0x10538 <wlxs_pick_surface+0x7c> @ imm = #-0x38
   1056c:      	mov	r0, r4
   10570:      	mov	r1, r11
   10574:      	mov	r2, r10
   10578:      	bl	0x1c8fc <wlxs_view_transform_to_local> @ imm = #0xc37c
   1057c:      	cmp	r0, #0
   10580:      	beq	0x10538 <wlxs_pick_surface+0x7c> @ imm = #-0x50
   10584:      	ldr	r9, [sp, #0x18]
   10588:      	add	r2, sp, #36
   1058c:      	ldr	r8, [sp, #0x1c]
   10590:      	cmp	r9, #0
   10594:      	ldr	r0, [r4]
   10598:      	addgt	lr, r9, #128
   1059c:      	suble	lr, r9, #127
   105a0:      	add	r3, lr, #255
   105a4:      	cmp	lr, #0
   105a8:      	movlt	lr, r3
   105ac:      	cmp	r8, #0
   105b0:      	addgt	r3, r8, #128
   105b4:      	suble	r3, r8, #127
   105b8:      	cmp	r3, #0
   105bc:      	add	r1, r3, #255
   105c0:      	asr	r12, lr, #8
   105c4:      	str	r12, [sp, #0x20]
   105c8:      	movlt	r3, r1
   105cc:      	add	r1, sp, #32
   105d0:      	asr	r3, r3, #8
   105d4:      	str	r3, [sp, #0x24]
   105d8:      	stmib	sp, {r3, r12}
   105dc:      	bl	0xe1b4 <_start+0x1298>  @ imm = #-0x2430
   105e0:      	ldmib	sp, {r3, r12}
   105e4:      	cmp	r0, #0
   105e8:      	beq	0x10538 <wlxs_pick_surface+0x7c> @ imm = #-0xb8
   105ec:      	ldr	r7, [sp, #0x20]
   105f0:      	sub	r11, r9, r12, lsl #8
   105f4:      	ldr	r10, [sp, #0x24]
   105f8:      	sub	r12, r8, r3, lsl #8
   105fc:      	ldr	lr, [sp, #0x14]
   10600:      	add	r2, r11, r7, lsl #8
   10604:      	str	r2, [r6]
   10608:      	add	r9, r12, r10, lsl #8
   1060c:      	str	r9, [r5]
   10610:      	str	r4, [lr]
   10614:      	add	sp, sp, #44
   10618:      	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}
   1061c:      	mov	r0, #0
   10620:      	add	sp, sp, #44
   10624:      	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}
   10628:      	ldr	r6, [pc, #0x94]         @ 0x106c4 <wlxs_pick_surface+0x208>
   1062c:      	movw	r2, #0x49c
   10630:      	ldr	r5, [pc, #0x90]         @ 0x106c8 <wlxs_pick_surface+0x20c>
   10634:      	add	r0, pc, r6
   10638:      	add	r1, pc, r5
   1063c:      	bl	0x1ea54 <npe_abort>     @ imm = #0xe410
   10640:      	ldr	r3, [pc, #0x84]         @ 0x106cc <wlxs_pick_surface+0x210>
   10644:      	movw	r2, #0x496
   10648:      	ldr	r4, [pc, #0x80]         @ 0x106d0 <wlxs_pick_surface+0x214>
   1064c:      	ldr	r6, [pc, #0x80]         @ 0x106d4 <wlxs_pick_surface+0x218>
   10650:      	add	r1, pc, r3
   10654:      	add	r3, r1, #572
   10658:      	add	r0, pc, r4
   1065c:      	add	r1, pc, r6
   10660:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x3fa0
   10664:      	ldr	r5, [pc, #0x6c]         @ 0x106d8 <wlxs_pick_surface+0x21c>
   10668:      	movw	r2, #0x495
   1066c:      	ldr	r11, [pc, #0x68]        @ 0x106dc <wlxs_pick_surface+0x220>
   10670:      	ldr	r10, [pc, #0x68]        @ 0x106e0 <wlxs_pick_surface+0x224>
   10674:      	add	r7, pc, r5
   10678:      	add	r0, pc, r11
   1067c:      	add	r3, r7, #572
   10680:      	add	r1, pc, r10
   10684:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x3fc4
   10688:      	ldr	r0, [pc, #0x54]         @ 0x106e4 <wlxs_pick_surface+0x228>
   1068c:      	movw	r2, #0x49c
   10690:      	ldr	r8, [pc, #0x50]         @ 0x106e8 <wlxs_pick_surface+0x22c>
   10694:      	add	r0, pc, r0
   10698:      	add	r1, pc, r8
   1069c:      	bl	0x1ea54 <npe_abort>     @ imm = #0xe3b0
   106a0:      	ldr	r12, [pc, #0x44]        @ 0x106ec <wlxs_pick_surface+0x230>
   106a4:      	movw	r2, #0x494
   106a8:      	ldr	lr, [pc, #0x40]         @ 0x106f0 <wlxs_pick_surface+0x234>
   106ac:      	ldr	r8, [pc, #0x40]         @ 0x106f4 <wlxs_pick_surface+0x238>
   106b0:      	add	r9, pc, r12
   106b4:      	add	r0, pc, lr
   106b8:      	add	r3, r9, #572
   106bc:      	add	r1, pc, r8
   106c0:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x4000
   106c4:      	andeq	r0, r1, r12, lsr #7
   106c8:      	andeq	pc, r0, r0, ror r1
   106cc:      	andeq	lr, r0, r8, asr #28
   106d0:      	andeq	r0, r1, r4, ror #6
   106d4:      	andeq	pc, r0, r12, asr #2
   106d8:      	andeq	lr, r0, r4, lsr #28
   106dc:      	andeq	r0, r1, r12, lsr r3
   106e0:      	andeq	pc, r0, r8, lsr #2
   106e4:      	andeq	r0, r1, r0, lsr r3
   106e8:      	andeq	pc, r0, r0, lsl r1
   106ec:      	andeq	lr, r0, r8, ror #27
   106f0:      	andeq	r2, r1, r8, ror #6
   106f4:      	andeq	pc, r0, r12, ror #1
   106f8:      	push	{r3, r4, r5, lr}
   106fc:      	mov	r5, r0
   10700:      	ldr	r3, [r0, #0x24]
   10704:      	mov	r4, r1
   10708:      	cmp	r3, #0
   1070c:      	beq	0x107a4 <wlxs_pick_surface+0x2e8> @ imm = #0x90
   10710:      	add	r1, r0, #32
   10714:      	sub	r2, r3, #12
   10718:      	cmp	r1, r3
   1071c:      	beq	0x1074c <wlxs_pick_surface+0x290> @ imm = #0x28
   10720:      	cmp	r2, r4
   10724:      	bne	0x10734 <wlxs_pick_surface+0x278> @ imm = #0x8
   10728:      	b	0x10764 <wlxs_pick_surface+0x2a8> @ imm = #0x34
   1072c:      	cmp	r4, r2
   10730:      	beq	0x10764 <wlxs_pick_surface+0x2a8> @ imm = #0x2c
   10734:      	ldr	r3, [r3, #0x4]
   10738:      	cmp	r3, #0
   1073c:      	beq	0x1078c <wlxs_pick_surface+0x2d0> @ imm = #0x48
   10740:      	cmp	r1, r3
   10744:      	sub	r2, r3, #12
   10748:      	bne	0x1072c <wlxs_pick_surface+0x270> @ imm = #-0x24
   1074c:      	add	r4, r4, #12
   10750:      	mov	r0, r4
   10754:      	bl	0xc6d4 <wl_list_remove@plt> @ imm = #-0x4088
   10758:      	mov	r0, r4
   1075c:      	pop	{r3, r4, r5, lr}
   10760:      	b	0xc590 <wl_list_init@plt> @ imm = #-0x41d8
   10764:      	ldr	lr, [r2, #0xc]
   10768:      	cmp	lr, r1
   1076c:      	beq	0x10780 <wlxs_pick_surface+0x2c4> @ imm = #0xc
   10770:      	cmp	lr, #0
   10774:      	beq	0x107bc <wlxs_pick_surface+0x300> @ imm = #0x40
   10778:      	sub	r0, lr, #12
   1077c:      	bl	0x1c1e0 <wlxs_surface_add_view+0xa0> @ imm = #0xba5c
   10780:      	mov	r3, #1
   10784:      	strb	r3, [r5, #0xbc]
   10788:      	b	0x1074c <wlxs_pick_surface+0x290> @ imm = #-0x44
   1078c:      	ldr	r0, [pc, #0x40]         @ 0x107d4 <wlxs_pick_surface+0x318>
   10790:      	movw	r2, #0x4e8
   10794:      	ldr	r12, [pc, #0x3c]        @ 0x107d8 <wlxs_pick_surface+0x31c>
   10798:      	add	r0, pc, r0
   1079c:      	add	r1, pc, r12
   107a0:      	bl	0x1ea54 <npe_abort>     @ imm = #0xe2ac
   107a4:      	ldr	r5, [pc, #0x30]         @ 0x107dc <wlxs_pick_surface+0x320>
   107a8:      	movw	r2, #0x4e8
   107ac:      	ldr	r12, [pc, #0x2c]        @ 0x107e0 <wlxs_pick_surface+0x324>
   107b0:      	add	r0, pc, r5
   107b4:      	add	r1, pc, r12
   107b8:      	bl	0x1ea54 <npe_abort>     @ imm = #0xe294
   107bc:      	ldr	r2, [pc, #0x20]         @ 0x107e4 <wlxs_pick_surface+0x328>
   107c0:      	ldr	r1, [pc, #0x20]         @ 0x107e8 <wlxs_pick_surface+0x32c>
   107c4:      	add	r0, pc, r2
   107c8:      	movw	r2, #0x4ee
   107cc:      	add	r1, pc, r1
   107d0:      	bl	0x1ea54 <npe_abort>     @ imm = #0xe27c
   107d4:      	andeq	r0, r1, r4, lsl #5
   107d8:      	andeq	pc, r0, r12
   107dc:      	andeq	r0, r1, r0, asr #4
   107e0:      	strdeq	lr, pc, [r0], -r4
   107e4:      	andeq	r0, r1, r8, asr #4
   107e8:      	ldrdeq	lr, pc, [r0], -r12
   107ec:      	push	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
   107f0:      	subs	r7, r0, #0
   107f4:      	sub	sp, sp, #36
   107f8:      	beq	0x10a9c <wlxs_pick_surface+0x5e0> @ imm = #0x29c
   107fc:      	ldr	r3, [r7, #0x24]
   10800:      	cmp	r3, #0
   10804:      	beq	0x10a84 <wlxs_pick_surface+0x5c8> @ imm = #0x278
   10808:      	add	r5, r7, #32
   1080c:      	sub	r4, r3, #12
   10810:      	cmp	r5, r3
   10814:      	mov	r6, #0
   10818:      	beq	0x10884 <wlxs_pick_surface+0x3c8> @ imm = #0x64
   1081c:      	mov	r8, #1
   10820:      	b	0x1083c <wlxs_pick_surface+0x380> @ imm = #0x14
   10824:      	ldr	r4, [r4, #0x10]
   10828:      	cmp	r4, #0
   1082c:      	beq	0x109dc <wlxs_pick_surface+0x520> @ imm = #0x1a8
   10830:      	cmp	r5, r4
   10834:      	sub	r4, r4, #12
   10838:      	beq	0x10884 <wlxs_pick_surface+0x3c8> @ imm = #0x44
   1083c:      	mov	r1, #3
   10840:      	mov	r0, r4
   10844:      	bl	0x1d278 <wlxs_view_setup_transform+0x8c> @ imm = #0xca2c
   10848:      	cmp	r0, #0
   1084c:      	mov	r0, r4
   10850:      	strbne	r8, [r7, #0xbc]
   10854:      	movne	r6, r4
   10858:      	bl	0x1c4f4 <wlxs_view_update_transform> @ imm = #0xbc94
   1085c:      	ldr	r0, [r4]
   10860:      	bl	0x1ac9c <wlxs_surface_set_alpha_picking_threshold+0x16c> @ imm = #0xa434
   10864:      	mov	r0, r4
   10868:      	mov	r1, #2
   1086c:      	bl	0x1d278 <wlxs_view_setup_transform+0x8c> @ imm = #0xca04
   10870:      	cmp	r0, #0
   10874:      	beq	0x10824 <wlxs_pick_surface+0x368> @ imm = #-0x58
   10878:      	mov	r0, r4
   1087c:      	bl	0x1d304 <wlxs_view_setup_transform+0x118> @ imm = #0xca80
   10880:      	b	0x10824 <wlxs_pick_surface+0x368> @ imm = #-0x64
   10884:      	ldrb	r0, [r7, #0xbc]
   10888:      	cmp	r0, #0
   1088c:      	bne	0x108d4 <wlxs_pick_surface+0x418> @ imm = #0x40
   10890:      	ldr	r10, [r7, #0x2c]
   10894:      	cmp	r10, #0
   10898:      	beq	0x10a6c <wlxs_pick_surface+0x5b0> @ imm = #0x1cc
   1089c:      	add	r7, r7, #40
   108a0:      	sub	r5, r10, #12
   108a4:      	cmp	r7, r10
   108a8:      	beq	0x108cc <wlxs_pick_surface+0x410> @ imm = #0x1c
   108ac:      	mov	r0, r5
   108b0:      	bl	0x1c4f4 <wlxs_view_update_transform> @ imm = #0xbc3c
   108b4:      	ldr	r11, [r5, #0x10]
   108b8:      	cmp	r11, #0
   108bc:      	beq	0x109f4 <wlxs_pick_surface+0x538> @ imm = #0x130
   108c0:      	cmp	r7, r11
   108c4:      	sub	r5, r11, #12
   108c8:      	bne	0x108ac <wlxs_pick_surface+0x3f0> @ imm = #-0x24
   108cc:      	add	sp, sp, #36
   108d0:      	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}
   108d4:      	add	r8, sp, #4
   108d8:      	mov	r0, r8
   108dc:      	bl	0x1737c <wlxs_region_init> @ imm = #0x6a98
   108e0:      	ldr	r1, [r7, #0x20]
   108e4:      	cmp	r1, #0
   108e8:      	beq	0x10a3c <wlxs_pick_surface+0x580> @ imm = #0x14c
   108ec:      	cmp	r5, r1
   108f0:      	sub	r4, r1, #12
   108f4:      	movne	r9, #0
   108f8:      	bne	0x1092c <wlxs_pick_surface+0x470> @ imm = #0x2c
   108fc:      	b	0x10958 <wlxs_pick_surface+0x49c> @ imm = #0x54
   10900:      	cmp	r6, r4
   10904:      	beq	0x10944 <wlxs_pick_surface+0x488> @ imm = #0x38
   10908:      	mov	r0, r8
   1090c:      	add	r1, r4, #248
   10910:      	bl	0x17f20 <wlxs_region_union_region> @ imm = #0x7608
   10914:      	ldr	r2, [r4, #0xc]
   10918:      	cmp	r2, #0
   1091c:      	beq	0x10a24 <wlxs_pick_surface+0x568> @ imm = #0x100
   10920:      	cmp	r5, r2
   10924:      	sub	r4, r2, #12
   10928:      	beq	0x10958 <wlxs_pick_surface+0x49c> @ imm = #0x28
   1092c:      	cmp	r9, #0
   10930:      	beq	0x10900 <wlxs_pick_surface+0x444> @ imm = #-0x38
   10934:      	mov	r0, r4
   10938:      	mov	r1, r8
   1093c:      	bl	0x1d28c <wlxs_view_setup_transform+0xa0> @ imm = #0xc948
   10940:      	b	0x10908 <wlxs_pick_surface+0x44c> @ imm = #-0x40
   10944:      	mov	r0, r6
   10948:      	mov	r1, r8
   1094c:      	bl	0x1d28c <wlxs_view_setup_transform+0xa0> @ imm = #0xc938
   10950:      	mov	r9, #1
   10954:      	b	0x10908 <wlxs_pick_surface+0x44c> @ imm = #-0x54
   10958:      	ldr	r4, [r7, #0x14]
   1095c:      	cmp	r4, #0
   10960:      	addne	r10, r7, #16
   10964:      	addne	r11, sp, #16
   10968:      	bne	0x109c0 <wlxs_pick_surface+0x504> @ imm = #0x50
   1096c:      	b	0x10a54 <wlxs_pick_surface+0x598> @ imm = #0xe0
   10970:      	mov	r0, r4
   10974:      	ldr	r5, [r4, #0x1c]
   10978:      	ldr	r6, [r4, #0x20]
   1097c:      	bl	0x142d0 <wlxs_output_get_width> @ imm = #0x394c
   10980:      	mov	r9, r0
   10984:      	mov	r0, r4
   10988:      	bl	0x14354 <wlxs_output_get_height> @ imm = #0x39c4
   1098c:      	mov	r1, r11
   10990:      	mov	r2, r8
   10994:      	add	r12, r9, r5
   10998:      	str	r5, [sp, #0x10]
   1099c:      	str	r12, [sp, #0x18]
   109a0:      	str	r6, [sp, #0x14]
   109a4:      	add	r3, r0, r6
   109a8:      	add	r0, r4, #48
   109ac:      	str	r3, [sp, #0x1c]
   109b0:      	bl	0x18298 <wlxs_region_copy_inversion> @ imm = #0x78e0
   109b4:      	ldr	r4, [r4, #0x4]
   109b8:      	cmp	r4, #0
   109bc:      	beq	0x10a0c <wlxs_pick_surface+0x550> @ imm = #0x48
   109c0:      	cmp	r10, r4
   109c4:      	bne	0x10970 <wlxs_pick_surface+0x4b4> @ imm = #-0x5c
   109c8:      	mov	r9, #0
   109cc:      	mov	r0, r8
   109d0:      	strb	r9, [r7, #0xbc]
   109d4:      	bl	0x173c0 <wlxs_region_fini> @ imm = #0x69e4
   109d8:      	b	0x10890 <wlxs_pick_surface+0x3d4> @ imm = #-0x150
   109dc:      	ldr	r5, [pc, #0xdc]         @ 0x10ac0 <wlxs_pick_surface+0x604>
   109e0:      	mov	r2, #1280
   109e4:      	ldr	r6, [pc, #0xd8]         @ 0x10ac4 <wlxs_pick_surface+0x608>
   109e8:      	add	r0, pc, r5
   109ec:      	add	r1, pc, r6
   109f0:      	bl	0x1ea54 <npe_abort>     @ imm = #0xe05c
   109f4:      	ldr	r12, [pc, #0xcc]        @ 0x10ac8 <wlxs_pick_surface+0x60c>
   109f8:      	movw	r2, #0x517
   109fc:      	ldr	lr, [pc, #0xc8]         @ 0x10acc <wlxs_pick_surface+0x610>
   10a00:      	add	r0, pc, r12
   10a04:      	add	r1, pc, lr
   10a08:      	bl	0x1ea54 <npe_abort>     @ imm = #0xe044
   10a0c:      	ldr	r0, [pc, #0xbc]         @ 0x10ad0 <wlxs_pick_surface+0x614>
   10a10:      	movw	r2, #0x4b9
   10a14:      	ldr	r1, [pc, #0xb8]         @ 0x10ad4 <wlxs_pick_surface+0x618>
   10a18:      	add	r0, pc, r0
   10a1c:      	add	r1, pc, r1
   10a20:      	bl	0x1ea54 <npe_abort>     @ imm = #0xe02c
   10a24:      	ldr	r11, [pc, #0xac]        @ 0x10ad8 <wlxs_pick_surface+0x61c>
   10a28:      	movw	r2, #0x4cf
   10a2c:      	ldr	lr, [pc, #0xa8]         @ 0x10adc <wlxs_pick_surface+0x620>
   10a30:      	add	r0, pc, r11
   10a34:      	add	r1, pc, lr
   10a38:      	bl	0x1ea54 <npe_abort>     @ imm = #0xe014
   10a3c:      	ldr	r7, [pc, #0x9c]         @ 0x10ae0 <wlxs_pick_surface+0x624>
   10a40:      	movw	r2, #0x4cf
   10a44:      	ldr	r8, [pc, #0x98]         @ 0x10ae4 <wlxs_pick_surface+0x628>
   10a48:      	add	r0, pc, r7
   10a4c:      	add	r1, pc, r8
   10a50:      	bl	0x1ea54 <npe_abort>     @ imm = #0xdffc
   10a54:      	ldr	r2, [pc, #0x8c]         @ 0x10ae8 <wlxs_pick_surface+0x62c>
   10a58:      	ldr	r10, [pc, #0x8c]        @ 0x10aec <wlxs_pick_surface+0x630>
   10a5c:      	add	r0, pc, r2
   10a60:      	movw	r2, #0x4b9
   10a64:      	add	r1, pc, r10
   10a68:      	bl	0x1ea54 <npe_abort>     @ imm = #0xdfe4
   10a6c:      	ldr	r3, [pc, #0x7c]         @ 0x10af0 <wlxs_pick_surface+0x634>
   10a70:      	movw	r2, #0x517
   10a74:      	ldr	r6, [pc, #0x78]         @ 0x10af4 <wlxs_pick_surface+0x638>
   10a78:      	add	r0, pc, r3
   10a7c:      	add	r1, pc, r6
   10a80:      	bl	0x1ea54 <npe_abort>     @ imm = #0xdfcc
   10a84:      	ldr	r9, [pc, #0x6c]         @ 0x10af8 <wlxs_pick_surface+0x63c>
   10a88:      	mov	r2, #1280
   10a8c:      	ldr	r12, [pc, #0x68]        @ 0x10afc <wlxs_pick_surface+0x640>
   10a90:      	add	r0, pc, r9
   10a94:      	add	r1, pc, r12
   10a98:      	bl	0x1ea54 <npe_abort>     @ imm = #0xdfb4
   10a9c:      	ldr	r3, [pc, #0x5c]         @ 0x10b00 <wlxs_pick_surface+0x644>
   10aa0:      	movw	r2, #0x4fc
   10aa4:      	ldr	r0, [pc, #0x58]         @ 0x10b04 <wlxs_pick_surface+0x648>
   10aa8:      	ldr	r1, [pc, #0x58]         @ 0x10b08 <wlxs_pick_surface+0x64c>
   10aac:      	add	r4, pc, r3
   10ab0:      	add	r0, pc, r0
   10ab4:      	add	r3, r4, #592
   10ab8:      	add	r1, pc, r1
   10abc:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x43fc
   10ac0:      	andeq	r0, r1, r4, lsr r0
   10ac4:      	strheq	lr, [r0], -r12
   10ac8:      	andeq	r0, r1, r12, lsl r0
   10acc:      	andeq	lr, r0, r4, lsr #27
   10ad0:      	andeq	lr, r0, r0, lsr #27
   10ad4:      	andeq	lr, r0, r12, lsl #27
   10ad8:      	strheq	pc, [r0], -r0
   10adc:      	andeq	lr, r0, r4, ror sp
   10ae0:      	andeq	pc, r0, r12, ror pc
   10ae4:      	andeq	lr, r0, r12, asr sp
   10ae8:      	andeq	lr, r0, r12, lsr #26
   10aec:      	andeq	lr, r0, r4, asr #26
   10af0:      	strheq	pc, [r0], -r4
   10af4:      	andeq	lr, r0, r12, lsr #26
   10af8:      	andeq	pc, r0, r0, ror #30
   10afc:      	andeq	lr, r0, r4, lsl sp
   10b00:      	andeq	lr, r0, r12, ror #19
   10b04:      	andeq	r1, r1, r12, ror #30
   10b08:      	strdeq	lr, pc, [r0], -r0

00010b0c <wlxs_compositor_frame_update>:
   10b0c:      	push	{r3, r4, r5, r6, r7, lr}
   10b10:      	subs	r7, r0, #0
   10b14:      	mov	r5, r1
   10b18:      	beq	0x10b9c <wlxs_compositor_frame_update+0x90> @ imm = #0x7c
   10b1c:      	cmp	r1, #0
   10b20:      	beq	0x10be4 <wlxs_compositor_frame_update+0xd8> @ imm = #0xbc
   10b24:      	ldr	r1, [pc, #0xdc]         @ 0x10c08 <wlxs_compositor_frame_update+0xfc>
   10b28:      	mov	r0, #3
   10b2c:      	ldr	r2, [r5, #0x28]
   10b30:      	add	r6, r7, #60
   10b34:      	add	r1, pc, r1
   10b38:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0xdd60
   10b3c:      	ldr	r0, [r7, #0x40]
   10b40:      	cmp	r6, r0
   10b44:      	ldr	r4, [r0, #0x4]
   10b48:      	bne	0x10b58 <wlxs_compositor_frame_update+0x4c> @ imm = #0x8
   10b4c:      	b	0x10b70 <wlxs_compositor_frame_update+0x64> @ imm = #0x1c
   10b50:      	mov	r0, r4
   10b54:      	mov	r4, r2
   10b58:      	ldr	r3, [r0, #0x8]
   10b5c:      	mov	r1, r5
   10b60:      	blx	r3
   10b64:      	cmp	r6, r4
   10b68:      	ldr	r2, [r4, #0x4]
   10b6c:      	bne	0x10b50 <wlxs_compositor_frame_update+0x44> @ imm = #-0x24
   10b70:      	mov	r0, r7
   10b74:      	bl	0x107ec <wlxs_pick_surface+0x330> @ imm = #-0x390
   10b78:      	ldr	r0, [r7]
   10b7c:      	bl	0xc71c <wl_display_get_event_loop@plt> @ imm = #-0x4468
   10b80:      	cmp	r0, #0
   10b84:      	beq	0x10bc0 <wlxs_compositor_frame_update+0xb4> @ imm = #0x34
   10b88:      	ldr	r4, [pc, #0x7c]         @ 0x10c0c <wlxs_compositor_frame_update+0x100>
   10b8c:      	mov	r2, r7
   10b90:      	add	r1, pc, r4
   10b94:      	pop	{r3, r4, r5, r6, r7, lr}
   10b98:      	b	0xcb24 <wl_event_loop_add_idle@plt> @ imm = #-0x407c
   10b9c:      	ldr	r3, [pc, #0x6c]         @ 0x10c10 <wlxs_compositor_frame_update+0x104>
   10ba0:      	movw	r2, #0x527
   10ba4:      	ldr	r0, [pc, #0x68]         @ 0x10c14 <wlxs_compositor_frame_update+0x108>
   10ba8:      	ldr	r7, [pc, #0x68]         @ 0x10c18 <wlxs_compositor_frame_update+0x10c>
   10bac:      	add	lr, pc, r3
   10bb0:      	add	r0, pc, r0
   10bb4:      	add	r3, lr, #632
   10bb8:      	add	r1, pc, r7
   10bbc:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x44fc
   10bc0:      	ldr	r0, [pc, #0x54]         @ 0x10c1c <wlxs_compositor_frame_update+0x110>
   10bc4:      	mov	r2, #1328
   10bc8:      	ldr	lr, [pc, #0x50]         @ 0x10c20 <wlxs_compositor_frame_update+0x114>
   10bcc:      	ldr	r7, [pc, #0x50]         @ 0x10c24 <wlxs_compositor_frame_update+0x118>
   10bd0:      	add	r12, pc, r0
   10bd4:      	add	r3, r12, #632
   10bd8:      	add	r0, pc, lr
   10bdc:      	add	r1, pc, r7
   10be0:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x4520
   10be4:      	ldr	r5, [pc, #0x3c]         @ 0x10c28 <wlxs_compositor_frame_update+0x11c>
   10be8:      	movw	r2, #0x528
   10bec:      	ldr	r6, [pc, #0x38]         @ 0x10c2c <wlxs_compositor_frame_update+0x120>
   10bf0:      	ldr	r12, [pc, #0x38]        @ 0x10c30 <wlxs_compositor_frame_update+0x124>
   10bf4:      	add	r1, pc, r5
   10bf8:      	add	r3, r1, #632
   10bfc:      	add	r0, pc, r6
   10c00:      	add	r1, pc, r12
   10c04:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x4544
   10c08:      	andeq	pc, r0, r12, lsl pc
   10c0c:      	<unknown>
   10c10:      	andeq	lr, r0, r12, ror #17
   10c14:      	andeq	r1, r1, r12, ror #28
   10c18:      	strdeq	lr, pc, [r0], -r0
   10c1c:      	andeq	lr, r0, r8, asr #17
   10c20:      	andeq	pc, r0, r12, lsl #29
   10c24:      	andeq	lr, r0, r12, asr #23
   10c28:      	andeq	lr, r0, r4, lsr #17
   10c2c:      	andeq	r0, r1, r8, lsr #15
   10c30:      	andeq	lr, r0, r8, lsr #23

00010c34 <wlxs_compositor_trigger_update>:
   10c34:      	cmp	r0, #0
   10c38:      	push	{r3, r4, r5, lr}
   10c3c:      	beq	0x10ca4 <wlxs_compositor_trigger_update+0x70> @ imm = #0x60
   10c40:      	ldr	r4, [r0, #0x14]
   10c44:      	cmp	r4, #0
   10c48:      	addne	r5, r0, #16
   10c4c:      	bne	0x10c68 <wlxs_compositor_trigger_update+0x34> @ imm = #0x14
   10c50:      	b	0x10c8c <wlxs_compositor_trigger_update+0x58> @ imm = #0x34
   10c54:      	mov	r0, r4
   10c58:      	bl	0x145dc <wlxs_output_trigger_update> @ imm = #0x397c
   10c5c:      	ldr	r4, [r4, #0x4]
   10c60:      	cmp	r4, #0
   10c64:      	beq	0x10c74 <wlxs_compositor_trigger_update+0x40> @ imm = #0x8
   10c68:      	cmp	r5, r4
   10c6c:      	bne	0x10c54 <wlxs_compositor_trigger_update+0x20> @ imm = #-0x20
   10c70:      	pop	{r3, r4, r5, pc}
   10c74:      	ldr	r0, [pc, #0x4c]         @ 0x10cc8 <wlxs_compositor_trigger_update+0x94>
   10c78:      	movw	r2, #0x539
   10c7c:      	ldr	r1, [pc, #0x48]         @ 0x10ccc <wlxs_compositor_trigger_update+0x98>
   10c80:      	add	r0, pc, r0
   10c84:      	add	r1, pc, r1
   10c88:      	bl	0x1ea54 <npe_abort>     @ imm = #0xddc4
   10c8c:      	ldr	r2, [pc, #0x3c]         @ 0x10cd0 <wlxs_compositor_trigger_update+0x9c>
   10c90:      	ldr	r3, [pc, #0x3c]         @ 0x10cd4 <wlxs_compositor_trigger_update+0xa0>
   10c94:      	add	r0, pc, r2
   10c98:      	movw	r2, #0x539
   10c9c:      	add	r1, pc, r3
   10ca0:      	bl	0x1ea54 <npe_abort>     @ imm = #0xddac
   10ca4:      	ldr	r4, [pc, #0x2c]         @ 0x10cd8 <wlxs_compositor_trigger_update+0xa4>
   10ca8:      	movw	r2, #0x537
   10cac:      	ldr	r12, [pc, #0x28]        @ 0x10cdc <wlxs_compositor_trigger_update+0xa8>
   10cb0:      	ldr	lr, [pc, #0x28]         @ 0x10ce0 <wlxs_compositor_trigger_update+0xac>
   10cb4:      	add	r5, pc, r4
   10cb8:      	add	r0, pc, r12
   10cbc:      	add	r3, r5, #664
   10cc0:      	add	r1, pc, lr
   10cc4:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x4604
   10cc8:      	andeq	pc, r0, r12, ror #27
   10ccc:      	andeq	lr, r0, r4, lsr #22
   10cd0:      	strdeq	lr, pc, [r0], -r4
   10cd4:      	andeq	lr, r0, r12, lsl #22
   10cd8:      	andeq	lr, r0, r4, ror #15
   10cdc:      	andeq	r1, r1, r4, ror #26
   10ce0:      	andeq	lr, r0, r8, ror #21

00010ce4 <wlxs_compositor_add_view>:
   10ce4:      	push	{r3, r4, r5, r6, r7, lr}
   10ce8:      	subs	r6, r0, #0
   10cec:      	mov	r5, r1
   10cf0:      	beq	0x10e38 <wlxs_compositor_add_view+0x154> @ imm = #0x140
   10cf4:      	cmp	r1, #0
   10cf8:      	beq	0x10df0 <wlxs_compositor_add_view+0x10c> @ imm = #0xf0
   10cfc:      	ldr	r3, [r6, #0x24]
   10d00:      	ldr	r7, [r6, #0x4]
   10d04:      	cmp	r3, #0
   10d08:      	beq	0x10dd8 <wlxs_compositor_add_view+0xf4> @ imm = #0xc8
   10d0c:      	add	lr, r6, #32
   10d10:      	sub	r12, r3, #12
   10d14:      	cmp	lr, r3
   10d18:      	beq	0x10d54 <wlxs_compositor_add_view+0x70> @ imm = #0x34
   10d1c:      	ldr	r4, [r1, #0x1c]
   10d20:      	ldr	r2, [r3, #0x10]
   10d24:      	cmp	r4, r2
   10d28:      	bge	0x10d3c <wlxs_compositor_add_view+0x58> @ imm = #0xc
   10d2c:      	b	0x10d54 <wlxs_compositor_add_view+0x70> @ imm = #0x20
   10d30:      	ldr	r0, [r3, #0x10]
   10d34:      	cmp	r0, r4
   10d38:      	bgt	0x10d54 <wlxs_compositor_add_view+0x70> @ imm = #0x14
   10d3c:      	ldr	r3, [r3, #0x4]
   10d40:      	cmp	r3, #0
   10d44:      	beq	0x10dc0 <wlxs_compositor_add_view+0xdc> @ imm = #0x74
   10d48:      	cmp	lr, r3
   10d4c:      	sub	r12, r3, #12
   10d50:      	bne	0x10d30 <wlxs_compositor_add_view+0x4c> @ imm = #-0x28
   10d54:      	ldr	r0, [r12, #0xc]
   10d58:      	add	r1, r5, #12
   10d5c:      	bl	0xc86c <wl_list_insert@plt> @ imm = #-0x44f8
   10d60:      	mov	r0, r5
   10d64:      	bl	0x1c1e0 <wlxs_surface_add_view+0xa0> @ imm = #0xb474
   10d68:      	cmp	r7, #0
   10d6c:      	beq	0x10d7c <wlxs_compositor_add_view+0x98> @ imm = #0x8
   10d70:      	ldr	r2, [r5, #0xf4]
   10d74:      	cmp	r2, #0
   10d78:      	beq	0x10dac <wlxs_compositor_add_view+0xc8> @ imm = #0x2c
   10d7c:      	ldr	r2, [r5]
   10d80:      	cmp	r2, #0
   10d84:      	beq	0x10e14 <wlxs_compositor_add_view+0x130> @ imm = #0x88
   10d88:      	ldr	r3, [r2, #0x28]
   10d8c:      	cmp	r3, #0
   10d90:      	popeq	{r3, r4, r5, r6, r7, pc}
   10d94:      	ldr	r12, [r5, #0xf0]
   10d98:      	cmp	r12, #0
   10d9c:      	popeq	{r3, r4, r5, r6, r7, pc}
   10da0:      	mov	r0, r6
   10da4:      	pop	{r3, r4, r5, r6, r7, lr}
   10da8:      	b	0x10c34 <wlxs_compositor_trigger_update> @ imm = #-0x17c
   10dac:      	mov	r0, r7
   10db0:      	mov	r3, r2
   10db4:      	mov	r1, r5
   10db8:      	bl	0x19208 <wlxs_inner_rect+0xafc> @ imm = #0x8448
   10dbc:      	b	0x10d7c <wlxs_compositor_add_view+0x98> @ imm = #-0x48
   10dc0:      	ldr	r1, [pc, #0x94]         @ 0x10e5c <wlxs_compositor_add_view+0x178>
   10dc4:      	mov	r2, #512
   10dc8:      	ldr	r4, [pc, #0x90]         @ 0x10e60 <wlxs_compositor_add_view+0x17c>
   10dcc:      	add	r0, pc, r1
   10dd0:      	add	r1, pc, r4
   10dd4:      	bl	0x1ea54 <npe_abort>     @ imm = #0xdc78
   10dd8:      	ldr	r0, [pc, #0x84]         @ 0x10e64 <wlxs_compositor_add_view+0x180>
   10ddc:      	mov	r2, #512
   10de0:      	ldr	r1, [pc, #0x80]         @ 0x10e68 <wlxs_compositor_add_view+0x184>
   10de4:      	add	r0, pc, r0
   10de8:      	add	r1, pc, r1
   10dec:      	bl	0x1ea54 <npe_abort>     @ imm = #0xdc60
   10df0:      	ldr	r4, [pc, #0x74]         @ 0x10e6c <wlxs_compositor_add_view+0x188>
   10df4:      	movw	r2, #0x1fb
   10df8:      	ldr	r12, [pc, #0x70]        @ 0x10e70 <wlxs_compositor_add_view+0x18c>
   10dfc:      	ldr	r5, [pc, #0x70]         @ 0x10e74 <wlxs_compositor_add_view+0x190>
   10e00:      	add	r3, pc, r4
   10e04:      	add	r0, pc, r12
   10e08:      	add	r3, r3, #696
   10e0c:      	add	r1, pc, r5
   10e10:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x4750
   10e14:      	ldr	r5, [pc, #0x5c]         @ 0x10e78 <wlxs_compositor_add_view+0x194>
   10e18:      	movw	r2, #0x212
   10e1c:      	ldr	r7, [pc, #0x58]         @ 0x10e7c <wlxs_compositor_add_view+0x198>
   10e20:      	ldr	lr, [pc, #0x58]         @ 0x10e80 <wlxs_compositor_add_view+0x19c>
   10e24:      	add	r6, pc, r5
   10e28:      	add	r0, pc, r7
   10e2c:      	add	r3, r6, #696
   10e30:      	add	r1, pc, lr
   10e34:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x4774
   10e38:      	ldr	r2, [pc, #0x44]         @ 0x10e84 <wlxs_compositor_add_view+0x1a0>
   10e3c:      	ldr	r7, [pc, #0x44]         @ 0x10e88 <wlxs_compositor_add_view+0x1a4>
   10e40:      	ldr	lr, [pc, #0x44]         @ 0x10e8c <wlxs_compositor_add_view+0x1a8>
   10e44:      	add	r6, pc, r2
   10e48:      	add	r0, pc, r7
   10e4c:      	movw	r2, #0x1fa
   10e50:      	add	r3, r6, #696
   10e54:      	add	r1, pc, lr
   10e58:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x4798
   10e5c:      	andeq	pc, r0, r0, asr r12
   10e60:      	ldrdeq	lr, pc, [r0], -r8
   10e64:      	andeq	pc, r0, r12, lsl #24
   10e68:      	andeq	lr, r0, r0, asr #19
   10e6c:      	muleq	r0, r8, r6
   10e70:      	andeq	pc, r0, r4, ror r7
   10e74:      	muleq	r0, r12, r9
   10e78:      	andeq	lr, r0, r4, ror r6
   10e7c:      	andeq	pc, r0, r4, asr r12
   10e80:      	andeq	lr, r0, r8, ror r9
   10e84:      	andeq	lr, r0, r4, asr r6
   10e88:      	ldrdeq	r1, r2, [r1], -r4
   10e8c:      	andeq	lr, r0, r4, asr r9

00010e90 <wlxs_compositor_add_client>:
   10e90:      	push	{r3, r4, r5, r6, r7, lr}
   10e94:      	subs	r4, r1, #0
   10e98:      	mov	r5, r0
   10e9c:      	beq	0x10ef8 <wlxs_compositor_add_client+0x68> @ imm = #0x54
   10ea0:      	cmp	r0, #0
   10ea4:      	beq	0x10f1c <wlxs_compositor_add_client+0x8c> @ imm = #0x70
   10ea8:      	ldr	r6, [pc, #0x90]         @ 0x10f40 <wlxs_compositor_add_client+0xb0>
   10eac:      	mov	r0, r4
   10eb0:      	add	r6, pc, r6
   10eb4:      	mov	r1, r6
   10eb8:      	bl	0xc9ec <wl_client_get_destroy_listener@plt> @ imm = #-0x44d4
   10ebc:      	cmp	r0, #0
   10ec0:      	popne	{r3, r4, r5, r6, r7, pc}
   10ec4:      	mov	r0, #24
   10ec8:      	bl	0xc8fc <malloc@plt>     @ imm = #-0x45d4
   10ecc:      	subs	r7, r0, #0
   10ed0:      	popeq	{r3, r4, r5, r6, r7, pc}
   10ed4:      	mov	r0, r4
   10ed8:      	add	r1, r7, #4
   10edc:      	str	r4, [r7]
   10ee0:      	str	r6, [r7, #0xc]
   10ee4:      	bl	0xc6e0 <wl_client_add_destroy_listener@plt> @ imm = #-0x480c
   10ee8:      	ldr	r0, [r5, #0xb0]
   10eec:      	add	r1, r7, #16
   10ef0:      	pop	{r3, r4, r5, r6, r7, lr}
   10ef4:      	b	0xc86c <wl_list_insert@plt> @ imm = #-0x4690
   10ef8:      	ldr	r2, [pc, #0x44]         @ 0x10f44 <wlxs_compositor_add_client+0xb4>
   10efc:      	ldr	r7, [pc, #0x44]         @ 0x10f48 <wlxs_compositor_add_client+0xb8>
   10f00:      	ldr	r12, [pc, #0x44]        @ 0x10f4c <wlxs_compositor_add_client+0xbc>
   10f04:      	add	r5, pc, r2
   10f08:      	add	r0, pc, r7
   10f0c:      	movw	r2, #0x54a
   10f10:      	add	r3, r5, #724
   10f14:      	add	r1, pc, r12
   10f18:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x4858
   10f1c:      	ldr	r3, [pc, #0x2c]         @ 0x10f50 <wlxs_compositor_add_client+0xc0>
   10f20:      	movw	r2, #0x54b
   10f24:      	ldr	r0, [pc, #0x28]         @ 0x10f54 <wlxs_compositor_add_client+0xc4>
   10f28:      	ldr	r4, [pc, #0x28]         @ 0x10f58 <wlxs_compositor_add_client+0xc8>
   10f2c:      	add	r1, pc, r3
   10f30:      	add	r3, r1, #724
   10f34:      	add	r0, pc, r0
   10f38:      	add	r1, pc, r4
   10f3c:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x487c
   10f40:      	<unknown>
   10f44:      	muleq	r0, r4, r5
   10f48:      	andeq	pc, r0, r4, lsr #21
   10f4c:      	muleq	r0, r4, r8
   10f50:      	andeq	lr, r0, r12, ror #10
   10f54:      	andeq	r1, r1, r8, ror #21
   10f58:      	andeq	lr, r0, r0, ror r8
   10f5c:      	push	{r4, r5, r6, r7, r8, lr}
   10f60:      	mov	r4, r0
   10f64:      	mov	r5, r1
   10f68:      	mov	r0, r1
   10f6c:      	ldr	r6, [pc, #0x58]         @ 0x10fcc <wlxs_compositor_add_client+0x13c>
   10f70:      	mov	r1, r4
   10f74:      	mov	r7, r3
   10f78:      	bl	0x10e90 <wlxs_compositor_add_client> @ imm = #-0xf0
   10f7c:      	ldr	r1, [pc, #0x4c]         @ 0x10fd0 <wlxs_compositor_add_client+0x140>
   10f80:      	add	r8, pc, r6
   10f84:      	mov	r3, r7
   10f88:      	mov	r0, r4
   10f8c:      	mov	r2, #1
   10f90:      	mov	r12, r8
   10f94:      	ldr	r1, [r8, r1]
   10f98:      	bl	0xc824 <wl_resource_create@plt> @ imm = #-0x477c
   10f9c:      	cmp	r0, #0
   10fa0:      	beq	0x10fc0 <wlxs_compositor_add_client+0x130> @ imm = #0x18
   10fa4:      	ldr	r2, [pc, #0x28]         @ 0x10fd4 <wlxs_compositor_add_client+0x144>
   10fa8:      	mov	r3, #0
   10fac:      	add	r12, pc, r2
   10fb0:      	mov	r2, r5
   10fb4:      	add	r1, r12, #8
   10fb8:      	pop	{r4, r5, r6, r7, r8, lr}
   10fbc:      	b	0xc74c <wl_resource_set_implementation@plt> @ imm = #-0x4878
   10fc0:      	mov	r0, r4
   10fc4:      	pop	{r4, r5, r6, r7, r8, lr}
   10fc8:      	b	0xc4f4 <wl_client_post_no_memory@plt> @ imm = #-0x4adc
   10fcc:      	andeq	r10, r1, r4, lsr #21
   10fd0:      	andeq	r0, r0, r4, ror r2
   10fd4:      	andeq	r10, r1, r0, ror #17
   10fd8:      	str	lr, [sp, #-0x4]!
   10fdc:      	sub	sp, sp, #12
   10fe0:      	mov	r2, #32
   10fe4:      	mov	r3, #9
   10fe8:      	strb	r1, [sp, #0x5]
   10fec:      	mov	r12, #35
   10ff0:      	ldr	r1, [r0]
   10ff4:      	strb	r2, [sp]
   10ff8:      	mov	r2, #10
   10ffc:      	strb	r3, [sp, #0x1]
   11000:      	mov	r3, #0
   11004:      	strb	r12, [sp, #0x2]
   11008:      	mov	r12, #13
   1100c:      	strb	r2, [sp, #0x3]
   11010:      	strb	r12, [sp, #0x4]
   11014:      	strb	r3, [sp, #0x6]
   11018:      	ldrb	r2, [r1]
   1101c:      	cmp	r2, #34
   11020:      	beq	0x11038 <wlxs_compositor_add_client+0x1a8> @ imm = #0x10
   11024:      	mov	r0, r1
   11028:      	mov	r1, sp
   1102c:      	bl	0xca7c <strcspn@plt>    @ imm = #-0x45b8
   11030:      	add	sp, sp, #12
   11034:      	ldr	pc, [sp], #4
   11038:      	add	r12, r1, #1
   1103c:      	str	r12, [r0]
   11040:      	ldrb	r0, [r1, #0x1]
   11044:      	cmp	r0, r3
   11048:      	beq	0x11030 <wlxs_compositor_add_client+0x1a0> @ imm = #-0x20
   1104c:      	cmp	r0, #34
   11050:      	bne	0x11060 <wlxs_compositor_add_client+0x1d0> @ imm = #0x8
   11054:      	b	0x11074 <wlxs_compositor_add_client+0x1e4> @ imm = #0x18
   11058:      	cmp	r2, #34
   1105c:      	beq	0x11074 <wlxs_compositor_add_client+0x1e4> @ imm = #0x10
   11060:      	add	r3, r3, #1
   11064:      	add	r0, r1, r3
   11068:      	ldrb	r2, [r0, #0x1]
   1106c:      	cmp	r2, #0
   11070:      	bne	0x11058 <wlxs_compositor_add_client+0x1c8> @ imm = #-0x20
   11074:      	mov	r0, r3
   11078:      	add	sp, sp, #12
   1107c:      	ldr	pc, [sp], #4
   11080:      	push	{r4, r5, r6, lr}
   11084:      	sub	sp, sp, #8
   11088:      	ldr	r4, [r0]
   1108c:      	mov	r5, r0
   11090:      	strb	r1, [sp, #0x4]
   11094:      	mov	r0, #10
   11098:      	strb	r0, [sp, #0x2]
   1109c:      	mov	r2, #32
   110a0:      	ldrb	r1, [r4]
   110a4:      	mov	r3, #9
   110a8:      	mov	r6, #13
   110ac:      	mov	r12, #0
   110b0:      	cmp	r1, #34
   110b4:      	mov	r1, sp
   110b8:      	addeq	r4, r4, #1
   110bc:      	streq	r4, [r5]
   110c0:      	strb	r6, [sp, #0x3]
   110c4:      	mov	r0, r4
   110c8:      	strb	r2, [sp]
   110cc:      	strb	r3, [sp, #0x1]
   110d0:      	strb	r12, [sp, #0x5]
   110d4:      	bl	0xca28 <strspn@plt>     @ imm = #-0x46b4
   110d8:      	add	r6, r4, r0
   110dc:      	str	r6, [r5]
   110e0:      	ldrb	r4, [r4, r0]
   110e4:      	cmp	r4, #35
   110e8:      	bne	0x110fc <wlxs_compositor_add_client+0x26c> @ imm = #0xc
   110ec:      	mov	r0, r6
   110f0:      	bl	0xc7d0 <strlen@plt>     @ imm = #-0x4928
   110f4:      	add	r2, r6, r0
   110f8:      	str	r2, [r5]
   110fc:      	add	sp, sp, #8
   11100:      	pop	{r4, r5, r6, pc}
   11104:      	push	{r3, r4, r5, r6, r7, lr}
   11108:      	lsrs	r7, r0, #3
   1110c:      	mov	r6, r2
   11110:      	beq	0x11154 <wlxs_compositor_add_client+0x2c4> @ imm = #0x3c
   11114:      	mov	r4, r1
   11118:      	mov	r5, #0
   1111c:      	b	0x1112c <wlxs_compositor_add_client+0x29c> @ imm = #0x8
   11120:      	cmp	r5, r7
   11124:      	add	r4, r4, #8
   11128:      	beq	0x1114c <wlxs_compositor_add_client+0x2bc> @ imm = #0x1c
   1112c:      	ldr	r0, [r4]
   11130:      	mov	r1, r6
   11134:      	bl	0xcaf4 <strcmp@plt>     @ imm = #-0x4648
   11138:      	add	r5, r5, #1
   1113c:      	cmp	r0, #0
   11140:      	bne	0x11120 <wlxs_compositor_add_client+0x290> @ imm = #-0x28
   11144:      	add	r0, r4, #4
   11148:      	pop	{r3, r4, r5, r6, r7, pc}
   1114c:      	mov	r0, #0
   11150:      	pop	{r3, r4, r5, r6, r7, pc}
   11154:      	mov	r0, r7
   11158:      	pop	{r3, r4, r5, r6, r7, pc}
   1115c:      	push	{r3, r4, r5, r6, r7, r8, r9, r10, r11, lr}
   11160:      	mov	r11, r0
   11164:      	ldr	r7, [r0]
   11168:      	mov	r0, r1
   1116c:      	mov	r10, r1
   11170:      	bl	0xc7d0 <strlen@plt>     @ imm = #-0x49a8
   11174:      	ldr	r6, [r11, #0x8]
   11178:      	lsr	r7, r7, #3
   1117c:      	cmp	r7, #0
   11180:      	mov	r8, r0
   11184:      	popeq	{r3, r4, r5, r6, r7, r8, r9, r10, r11, pc}
   11188:      	mov	r4, #0
   1118c:      	b	0x1119c <wlxs_compositor_add_client+0x30c> @ imm = #0x8
   11190:      	add	r4, r4, #1
   11194:      	cmp	r7, r4
   11198:      	bls	0x1120c <wlxs_compositor_add_client+0x37c> @ imm = #0x6c
   1119c:      	ldr	r5, [r6, r4, lsl #3]
   111a0:      	mov	r1, r10
   111a4:      	mov	r2, r8
   111a8:      	add	r9, r6, r4, lsl #3
   111ac:      	mov	r0, r5
   111b0:      	bl	0xca88 <strncmp@plt>    @ imm = #-0x4730
   111b4:      	cmp	r0, #0
   111b8:      	bne	0x11190 <wlxs_compositor_add_client+0x300> @ imm = #-0x30
   111bc:      	ldrb	r3, [r5, r8]
   111c0:      	cmp	r3, #46
   111c4:      	cmpne	r3, #0
   111c8:      	bne	0x11190 <wlxs_compositor_add_client+0x300> @ imm = #-0x40
   111cc:      	sub	r7, r7, #1
   111d0:      	mov	r0, r5
   111d4:      	bl	0xc728 <free@plt>       @ imm = #-0x4ab4
   111d8:      	ldr	r0, [r9, #0x4]
   111dc:      	bl	0xc728 <free@plt>       @ imm = #-0x4abc
   111e0:      	cmp	r7, r4
   111e4:      	ldr	r2, [r11]
   111e8:      	add	r0, r6, r7, lsl #3
   111ec:      	sub	r4, r4, #1
   111f0:      	sub	r1, r2, #8
   111f4:      	str	r1, [r11]
   111f8:      	ldmhi	r0, {r0, r1}
   111fc:      	add	r4, r4, #1
   11200:      	stmhi	r9, {r0, r1}
   11204:      	cmp	r7, r4
   11208:      	bhi	0x1119c <wlxs_compositor_add_client+0x30c> @ imm = #-0x74
   1120c:      	pop	{r3, r4, r5, r6, r7, r8, r9, r10, r11, pc}
   11210:      	push	{r3, r4, r5, r6, r7, lr}
   11214:      	mov	r4, r0
   11218:      	mov	r6, r1
   1121c:      	mov	r7, r2
   11220:      	ldr	r0, [r0]
   11224:      	mov	r2, r6
   11228:      	ldr	r1, [r4, #0x8]
   1122c:      	bl	0x11104 <wlxs_compositor_add_client+0x274> @ imm = #-0x130
   11230:      	subs	r5, r0, #0
   11234:      	beq	0x11250 <wlxs_compositor_add_client+0x3c0> @ imm = #0x14
   11238:      	ldr	r0, [r5]
   1123c:      	bl	0xc728 <free@plt>       @ imm = #-0x4b1c
   11240:      	mov	r0, r7
   11244:      	bl	0xcad0 <__strdup@plt>   @ imm = #-0x477c
   11248:      	str	r0, [r5]
   1124c:      	pop	{r3, r4, r5, r6, r7, pc}
   11250:      	mov	r0, r6
   11254:      	bl	0xcad0 <__strdup@plt>   @ imm = #-0x478c
   11258:      	mov	r6, r0
   1125c:      	mov	r0, r7
   11260:      	bl	0xcad0 <__strdup@plt>   @ imm = #-0x4798
   11264:      	mov	r1, #8
   11268:      	mov	r5, r0
   1126c:      	mov	r0, r4
   11270:      	bl	0xc77c <wl_array_add@plt> @ imm = #-0x4afc
   11274:      	str	r6, [r0]
   11278:      	str	r5, [r0, #0x4]
   1127c:      	pop	{r3, r4, r5, r6, r7, pc}
   11280:      	push	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
   11284:      	sub	sp, sp, #44
   11288:      	ldr	r4, [pc, #0x1c4]        @ 0x11454 <wlxs_compositor_add_client+0x5c4>
   1128c:      	add	r6, sp, #36
   11290:      	ldr	r7, [pc, #0x1c0]        @ 0x11458 <wlxs_compositor_add_client+0x5c8>
   11294:      	mov	r3, #0
   11298:      	mov	r10, r0
   1129c:      	str	r1, [sp, #0x8]
   112a0:      	movw	r0, #0x6667
   112a4:      	add	r1, sp, #28
   112a8:      	movt	r0, #0x6666
   112ac:      	add	r2, sp, #32
   112b0:      	add	r5, pc, r4
   112b4:      	add	r8, pc, r7
   112b8:      	str	r3, [sp, #0x1c]
   112bc:      	str	r3, [sp, #0x20]
   112c0:      	str	r1, [sp, #0x10]
   112c4:      	str	r0, [sp, #0x4]
   112c8:      	str	r2, [sp, #0xc]
   112cc:      	str	r5, [sp]
   112d0:      	str	r8, [sp, #0x14]
   112d4:      	add	r0, sp, #28
   112d8:      	add	r1, sp, #32
   112dc:      	mov	r2, #10
   112e0:      	ldr	r3, [sp, #0x8]
   112e4:      	bl	0xc914 <__getdelim@plt> @ imm = #-0x49d8
   112e8:      	cmp	r0, #0
   112ec:      	ble	0x11440 <wlxs_compositor_add_client+0x5b0> @ imm = #0x14c
   112f0:      	ldr	r9, [sp, #0x1c]
   112f4:      	mov	r0, r6
   112f8:      	mov	r1, #0
   112fc:      	str	r9, [sp, #0x24]
   11300:      	bl	0x11080 <wlxs_compositor_add_client+0x1f0> @ imm = #-0x288
   11304:      	mov	r0, r6
   11308:      	mov	r1, #61
   1130c:      	bl	0x10fd8 <wlxs_compositor_add_client+0x148> @ imm = #-0x33c
   11310:      	subs	r7, r0, #0
   11314:      	beq	0x112d4 <wlxs_compositor_add_client+0x444> @ imm = #-0x48
   11318:      	ldr	r9, [sp, #0x24]
   1131c:      	mov	r0, r6
   11320:      	mov	r1, #61
   11324:      	mov	r4, #0
   11328:      	add	r11, r9, r7
   1132c:      	str	r11, [sp, #0x24]
   11330:      	bl	0x11080 <wlxs_compositor_add_client+0x1f0> @ imm = #-0x2b8
   11334:      	mov	r12, #0
   11338:      	mov	r1, r9
   1133c:      	strb	r12, [r9, r7]
   11340:      	mov	r0, r10
   11344:      	add	r11, r7, #3
   11348:      	bl	0x1115c <wlxs_compositor_add_client+0x2cc> @ imm = #-0x1f4
   1134c:      	b	0x113bc <wlxs_compositor_add_client+0x52c> @ imm = #0x68
   11350:      	bl	0x1eb90 <wmalloc_real>  @ imm = #0xd838
   11354:      	mov	r1, r9
   11358:      	mov	r2, r7
   1135c:      	mov	r5, r0
   11360:      	bl	0xc5d8 <strncpy@plt>    @ imm = #-0x4d90
   11364:      	ldr	r0, [sp, #0x4]
   11368:      	asr	r2, r4, #31
   1136c:      	mov	r3, r5
   11370:      	mov	r12, #46
   11374:      	strb	r12, [r3, r7]!
   11378:      	smull	r0, r1, r0, r4
   1137c:      	mov	r0, #0
   11380:      	strb	r0, [r3, #0x2]
   11384:      	rsb	r1, r2, r1, asr #2
   11388:      	add	r2, r1, r1, lsl #2
   1138c:      	sub	r12, r4, r2, lsl #1
   11390:      	add	r0, r12, #48
   11394:      	strb	r0, [r3, #0x1]
   11398:      	mov	r1, #8
   1139c:      	mov	r0, r10
   113a0:      	bl	0xc77c <wl_array_add@plt> @ imm = #-0x4c2c
   113a4:      	ldr	r3, [sp, #0x24]
   113a8:      	add	r4, r4, #1
   113ac:      	stm	r0, {r5, r8}
   113b0:      	ldrb	r8, [r3]
   113b4:      	cmp	r8, #0
   113b8:      	beq	0x112d4 <wlxs_compositor_add_client+0x444> @ imm = #-0xec
   113bc:      	mov	r1, #44
   113c0:      	mov	r0, r6
   113c4:      	bl	0x10fd8 <wlxs_compositor_add_client+0x148> @ imm = #-0x3f4
   113c8:      	mov	r1, r0
   113cc:      	mov	r5, r0
   113d0:      	ldr	r0, [sp, #0x24]
   113d4:      	bl	0xc6bc <__strndup@plt>  @ imm = #-0x4d20
   113d8:      	ldr	r3, [sp, #0x24]
   113dc:      	mov	r1, #44
   113e0:      	add	r2, r3, r5
   113e4:      	str	r2, [sp, #0x24]
   113e8:      	mov	r8, r0
   113ec:      	mov	r0, r6
   113f0:      	bl	0x11080 <wlxs_compositor_add_client+0x1f0> @ imm = #-0x378
   113f4:      	cmp	r4, #0
   113f8:      	mov	r0, r11
   113fc:      	ldr	r1, [sp]
   11400:      	mov	r2, #174
   11404:      	bne	0x11350 <wlxs_compositor_add_client+0x4c0> @ imm = #-0xbc
   11408:      	ldr	lr, [sp, #0x24]
   1140c:      	ldrb	r12, [lr]
   11410:      	cmp	r12, #0
   11414:      	bne	0x11350 <wlxs_compositor_add_client+0x4c0> @ imm = #-0xcc
   11418:      	ldr	r1, [sp, #0x14]
   1141c:      	mov	r2, #182
   11420:      	add	r0, r7, #1
   11424:      	bl	0x1eb90 <wmalloc_real>  @ imm = #0xd764
   11428:      	mov	r1, r9
   1142c:      	mov	r2, r7
   11430:      	mov	r5, r0
   11434:      	bl	0xc5d8 <strncpy@plt>    @ imm = #-0x4e64
   11438:      	strb	r4, [r5, r7]
   1143c:      	b	0x11398 <wlxs_compositor_add_client+0x508> @ imm = #-0xac
   11440:      	ldr	r0, [sp, #0x1c]
   11444:      	bl	0xc728 <free@plt>       @ imm = #-0x4d24
   11448:      	mov	r0, #0
   1144c:      	add	sp, sp, #44
   11450:      	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}
   11454:      	andeq	pc, r0, r12, asr #16
   11458:      	andeq	pc, r0, r8, asr #16

0001145c <wlxs_config_get_string>:
   1145c:      	subs	r3, r0, #0
   11460:      	push	{r4, lr}
   11464:      	mov	r4, r2
   11468:      	beq	0x114a4 <wlxs_config_get_string+0x48> @ imm = #0x34
   1146c:      	cmp	r1, #0
   11470:      	beq	0x114e4 <wlxs_config_get_string+0x88> @ imm = #0x6c
   11474:      	cmp	r2, #0
   11478:      	beq	0x114c4 <wlxs_config_get_string+0x68> @ imm = #0x44
   1147c:      	mov	r2, r1
   11480:      	ldr	r0, [r3]
   11484:      	ldr	r1, [r3, #0x8]
   11488:      	bl	0x11104 <wlxs_compositor_add_client+0x274> @ imm = #-0x38c
   1148c:      	cmp	r0, #0
   11490:      	ldrne	r1, [r0]
   11494:      	movne	r0, #0
   11498:      	mvneq	r0, #0
   1149c:      	strne	r1, [r4]
   114a0:      	pop	{r4, pc}
   114a4:      	ldr	r1, [pc, #0x58]         @ 0x11504 <wlxs_config_get_string+0xa8>
   114a8:      	mov	r2, #203
   114ac:      	ldr	r4, [pc, #0x54]         @ 0x11508 <wlxs_config_get_string+0xac>
   114b0:      	ldr	r12, [pc, #0x54]        @ 0x1150c <wlxs_config_get_string+0xb0>
   114b4:      	add	r0, pc, r1
   114b8:      	add	r1, pc, r4
   114bc:      	add	r3, pc, r12
   114c0:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x4e00
   114c4:      	ldr	r0, [pc, #0x44]         @ 0x11510 <wlxs_config_get_string+0xb4>
   114c8:      	mov	r2, #205
   114cc:      	ldr	r4, [pc, #0x40]         @ 0x11514 <wlxs_config_get_string+0xb8>
   114d0:      	ldr	r12, [pc, #0x40]        @ 0x11518 <wlxs_config_get_string+0xbc>
   114d4:      	add	r0, pc, r0
   114d8:      	add	r1, pc, r4
   114dc:      	add	r3, pc, r12
   114e0:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x4e20
   114e4:      	ldr	r2, [pc, #0x30]         @ 0x1151c <wlxs_config_get_string+0xc0>
   114e8:      	ldr	lr, [pc, #0x30]         @ 0x11520 <wlxs_config_get_string+0xc4>
   114ec:      	ldr	r3, [pc, #0x30]         @ 0x11524 <wlxs_config_get_string+0xc8>
   114f0:      	add	r0, pc, r2
   114f4:      	add	r1, pc, lr
   114f8:      	mov	r2, #204
   114fc:      	add	r3, pc, r3
   11500:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x4e40
   11504:      	andeq	pc, r0, r8, asr r6
   11508:      	andeq	pc, r0, r4, asr #12
   1150c:      	<unknown>
   11510:      	andeq	pc, r0, r4, asr #12
   11514:      	andeq	pc, r0, r4, lsr #12
   11518:      	strheq	pc, [r0], -r0
   1151c:      	andeq	pc, r0, r4, lsr #12
   11520:      	andeq	pc, r0, r8, lsl #12
   11524:      	muleq	r0, r0, r5

00011528 <wlxs_config_get_int>:
   11528:      	subs	r3, r0, #0
   1152c:      	push	{r4, lr}
   11530:      	mov	r4, r2
   11534:      	sub	sp, sp, #8
   11538:      	beq	0x115f4 <wlxs_config_get_int+0xcc> @ imm = #0xb4
   1153c:      	cmp	r1, #0
   11540:      	beq	0x115d0 <wlxs_config_get_int+0xa8> @ imm = #0x88
   11544:      	cmp	r2, #0
   11548:      	beq	0x115ac <wlxs_config_get_int+0x84> @ imm = #0x5c
   1154c:      	mov	r2, r1
   11550:      	ldr	r0, [r3]
   11554:      	ldr	r1, [r3, #0x8]
   11558:      	bl	0x11104 <wlxs_compositor_add_client+0x274> @ imm = #-0x45c
   1155c:      	cmp	r0, #0
   11560:      	beq	0x115a0 <wlxs_config_get_int+0x78> @ imm = #0x38
   11564:      	ldr	r1, [r0]
   11568:      	cmp	r1, #0
   1156c:      	moveq	r0, r1
   11570:      	beq	0x115a4 <wlxs_config_get_int+0x7c> @ imm = #0x2c
   11574:      	add	r1, sp, #8
   11578:      	mov	r2, #0
   1157c:      	str	r2, [r1, #-0x4]!
   11580:      	ldr	r0, [r0]
   11584:      	bl	0xc854 <strtol@plt>     @ imm = #-0x4d38
   11588:      	ldr	r2, [sp, #0x4]
   1158c:      	ldrb	r12, [r2]
   11590:      	cmp	r12, #0
   11594:      	streq	r0, [r4]
   11598:      	moveq	r0, r12
   1159c:      	beq	0x115a4 <wlxs_config_get_int+0x7c> @ imm = #0x0
   115a0:      	mvn	r0, #0
   115a4:      	add	sp, sp, #8
   115a8:      	pop	{r4, pc}
   115ac:      	ldr	r0, [pc, #0x64]         @ 0x11618 <wlxs_config_get_int+0xf0>
   115b0:      	mov	r2, #220
   115b4:      	ldr	r3, [pc, #0x60]         @ 0x1161c <wlxs_config_get_int+0xf4>
   115b8:      	ldr	r4, [pc, #0x60]         @ 0x11620 <wlxs_config_get_int+0xf8>
   115bc:      	add	lr, pc, r0
   115c0:      	add	r0, pc, r3
   115c4:      	add	r3, lr, #24
   115c8:      	add	r1, pc, r4
   115cc:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x4f0c
   115d0:      	ldr	r1, [pc, #0x4c]         @ 0x11624 <wlxs_config_get_int+0xfc>
   115d4:      	mov	r2, #219
   115d8:      	ldr	r0, [pc, #0x48]         @ 0x11628 <wlxs_config_get_int+0x100>
   115dc:      	ldr	lr, [pc, #0x48]         @ 0x1162c <wlxs_config_get_int+0x104>
   115e0:      	add	r12, pc, r1
   115e4:      	add	r0, pc, r0
   115e8:      	add	r3, r12, #24
   115ec:      	add	r1, pc, lr
   115f0:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x4f30
   115f4:      	ldr	r2, [pc, #0x34]         @ 0x11630 <wlxs_config_get_int+0x108>
   115f8:      	ldr	r4, [pc, #0x34]         @ 0x11634 <wlxs_config_get_int+0x10c>
   115fc:      	ldr	r1, [pc, #0x34]         @ 0x11638 <wlxs_config_get_int+0x110>
   11600:      	add	r3, pc, r2
   11604:      	add	r0, pc, r4
   11608:      	mov	r2, #218
   1160c:      	add	r3, r3, #24
   11610:      	add	r1, pc, r1
   11614:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x4f54
   11618:      	<unknown>
   1161c:      	andeq	pc, r0, r8, asr r5
   11620:      	andeq	pc, r0, r4, lsr r5
   11624:      	andeq	pc, r0, r12, lsr #9
   11628:      	andeq	pc, r0, r0, lsr r5
   1162c:      	andeq	pc, r0, r0, lsl r5
   11630:      	andeq	pc, r0, r12, lsl #9
   11634:      	andeq	pc, r0, r8, lsl #10
   11638:      	andeq	pc, r0, r12, ror #9

0001163c <wlxs_config_set_flag>:
   1163c:      	subs	r12, r0, #0
   11640:      	mov	r3, r1
   11644:      	push	{r4, lr}
   11648:      	sub	sp, sp, #8
   1164c:      	beq	0x1168c <wlxs_config_set_flag+0x50> @ imm = #0x38
   11650:      	cmp	r1, #0
   11654:      	beq	0x116b0 <wlxs_config_set_flag+0x74> @ imm = #0x54
   11658:      	ldr	r1, [pc, #0x74]         @ 0x116d4 <wlxs_config_set_flag+0x98>
   1165c:      	add	r0, sp, #8
   11660:      	add	r2, r0, r2, lsl #2
   11664:      	add	lr, sp, #8
   11668:      	add	r4, pc, r1
   1166c:      	ldm	r4, {r0, r1}
   11670:      	stmdb	lr, {r0, r1}
   11674:      	mov	r0, r12
   11678:      	ldr	r2, [r2, #-0x8]
   1167c:      	mov	r1, r3
   11680:      	add	sp, sp, #8
   11684:      	pop	{r4, lr}
   11688:      	b	0x11210 <wlxs_compositor_add_client+0x380> @ imm = #-0x480
   1168c:      	ldr	r0, [pc, #0x44]         @ 0x116d8 <wlxs_config_set_flag+0x9c>
   11690:      	mov	r2, #241
   11694:      	ldr	r12, [pc, #0x40]        @ 0x116dc <wlxs_config_set_flag+0xa0>
   11698:      	ldr	r1, [pc, #0x40]         @ 0x116e0 <wlxs_config_set_flag+0xa4>
   1169c:      	add	lr, pc, r0
   116a0:      	add	r3, lr, #44
   116a4:      	add	r0, pc, r12
   116a8:      	add	r1, pc, r1
   116ac:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x4fec
   116b0:      	ldr	r12, [pc, #0x2c]        @ 0x116e4 <wlxs_config_set_flag+0xa8>
   116b4:      	mov	r2, #242
   116b8:      	ldr	r1, [pc, #0x28]         @ 0x116e8 <wlxs_config_set_flag+0xac>
   116bc:      	ldr	r4, [pc, #0x28]         @ 0x116ec <wlxs_config_set_flag+0xb0>
   116c0:      	add	r3, pc, r12
   116c4:      	add	r0, pc, r1
   116c8:      	add	r3, r3, #44
   116cc:      	add	r1, pc, r4
   116d0:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x5010
   116d4:      	andeq	r10, r1, r0, ror r7
   116d8:      	<unknown>
   116dc:      	andeq	pc, r0, r8, ror #8
   116e0:      	andeq	pc, r0, r4, asr r4
   116e4:      	andeq	pc, r0, r12, asr #7
   116e8:      	andeq	pc, r0, r0, asr r4
   116ec:      	andeq	pc, r0, r0, lsr r4

000116f0 <wlxs_config_get_flag>:
   116f0:      	push	{r4, lr}
   116f4:      	cmp	r0, #0
   116f8:      	sub	sp, sp, #8
   116fc:      	mov	r4, #0
   11700:      	str	r4, [sp, #0x4]
   11704:      	beq	0x1175c <wlxs_config_get_flag+0x6c> @ imm = #0x50
   11708:      	cmp	r1, #0
   1170c:      	beq	0x11738 <wlxs_config_get_flag+0x48> @ imm = #0x24
   11710:      	add	r2, sp, #4
   11714:      	bl	0x11528 <wlxs_config_get_int> @ imm = #-0x1f4
   11718:      	cmp	r0, #0
   1171c:      	movne	r0, r4
   11720:      	bne	0x11730 <wlxs_config_get_flag+0x40> @ imm = #0x8
   11724:      	ldr	r0, [sp, #0x4]
   11728:      	adds	r0, r0, #0
   1172c:      	movne	r0, #1
   11730:      	add	sp, sp, #8
   11734:      	pop	{r4, pc}
   11738:      	ldr	r1, [pc, #0x40]         @ 0x11780 <wlxs_config_get_flag+0x90>
   1173c:      	mov	r2, #252
   11740:      	ldr	lr, [pc, #0x3c]         @ 0x11784 <wlxs_config_get_flag+0x94>
   11744:      	ldr	r4, [pc, #0x3c]         @ 0x11788 <wlxs_config_get_flag+0x98>
   11748:      	add	r12, pc, r1
   1174c:      	add	r0, pc, lr
   11750:      	add	r3, r12, #68
   11754:      	add	r1, pc, r4
   11758:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x5098
   1175c:      	ldr	r2, [pc, #0x28]         @ 0x1178c <wlxs_config_get_flag+0x9c>
   11760:      	ldr	r0, [pc, #0x28]         @ 0x11790 <wlxs_config_get_flag+0xa0>
   11764:      	ldr	r1, [pc, #0x28]         @ 0x11794 <wlxs_config_get_flag+0xa4>
   11768:      	add	r3, pc, r2
   1176c:      	add	r0, pc, r0
   11770:      	mov	r2, #251
   11774:      	add	r3, r3, #68
   11778:      	add	r1, pc, r1
   1177c:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x50bc
   11780:      	andeq	pc, r0, r4, asr #6
   11784:      	andeq	pc, r0, r8, asr #7
   11788:      	andeq	pc, r0, r8, lsr #7
   1178c:      	andeq	pc, r0, r4, lsr #6
   11790:      	andeq	pc, r0, r0, lsr #7
   11794:      	andeq	pc, r0, r4, lsl #7

00011798 <wlxs_config_has_any>:
   11798:      	subs	r3, r0, #0
   1179c:      	push	{r4, r5, r6, r7, r8, lr}
   117a0:      	mov	r5, r1
   117a4:      	beq	0x11830 <wlxs_config_has_any+0x98> @ imm = #0x84
   117a8:      	cmp	r1, #0
   117ac:      	beq	0x1180c <wlxs_config_has_any+0x74> @ imm = #0x58
   117b0:      	mov	r0, r1
   117b4:      	ldr	r6, [r3]
   117b8:      	ldr	r7, [r3, #0x8]
   117bc:      	bl	0xc7d0 <strlen@plt>     @ imm = #-0x4ff4
   117c0:      	lsr	r6, r6, #3
   117c4:      	cmp	r6, #0
   117c8:      	mov	r8, r0
   117cc:      	beq	0x11804 <wlxs_config_has_any+0x6c> @ imm = #0x30
   117d0:      	mov	r4, #0
   117d4:      	b	0x117e4 <wlxs_config_has_any+0x4c> @ imm = #0x8
   117d8:      	add	r4, r4, #1
   117dc:      	cmp	r4, r6
   117e0:      	beq	0x11804 <wlxs_config_has_any+0x6c> @ imm = #0x1c
   117e4:      	ldr	r0, [r7, r4, lsl #3]
   117e8:      	mov	r1, r5
   117ec:      	mov	r2, r8
   117f0:      	bl	0xca88 <strncmp@plt>    @ imm = #-0x4d70
   117f4:      	cmp	r0, #0
   117f8:      	bne	0x117d8 <wlxs_config_has_any+0x40> @ imm = #-0x28
   117fc:      	mov	r0, #1
   11800:      	pop	{r4, r5, r6, r7, r8, pc}
   11804:      	mov	r0, #0
   11808:      	pop	{r4, r5, r6, r7, r8, pc}
   1180c:      	ldr	r0, [pc, #0x40]         @ 0x11854 <wlxs_config_has_any+0xbc>
   11810:      	mov	r2, #260
   11814:      	ldr	r4, [pc, #0x3c]         @ 0x11858 <wlxs_config_has_any+0xc0>
   11818:      	ldr	r5, [pc, #0x3c]         @ 0x1185c <wlxs_config_has_any+0xc4>
   1181c:      	add	r1, pc, r0
   11820:      	add	r3, r1, #92
   11824:      	add	r0, pc, r4
   11828:      	add	r1, pc, r5
   1182c:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x516c
   11830:      	ldr	r2, [pc, #0x28]         @ 0x11860 <wlxs_config_has_any+0xc8>
   11834:      	ldr	r8, [pc, #0x28]         @ 0x11864 <wlxs_config_has_any+0xcc>
   11838:      	ldr	r12, [pc, #0x28]        @ 0x11868 <wlxs_config_has_any+0xd0>
   1183c:      	add	r7, pc, r2
   11840:      	add	r0, pc, r8
   11844:      	movw	r2, #0x103
   11848:      	add	r3, r7, #92
   1184c:      	add	r1, pc, r12
   11850:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x5190
   11854:      	andeq	pc, r0, r0, ror r2
   11858:      	<unknown>
   1185c:      	<unknown>
   11860:      	andeq	pc, r0, r0, asr r2
   11864:      	andeq	pc, r0, r12, asr #5
   11868:      	strheq	pc, [r0], -r0
   1186c:      	ldr	r2, [pc, #0x24]         @ 0x11898 <wlxs_config_has_any+0x100>
   11870:      	mov	r1, #12
   11874:      	push	{r4, lr}
   11878:      	add	r2, pc, r2
   1187c:      	movw	r3, #0x117
   11880:      	mov	r0, #1
   11884:      	bl	0x1eb6c <wcalloc_real>  @ imm = #0xd2e0
   11888:      	mov	r4, r0
   1188c:      	bl	0xc968 <wl_array_init@plt> @ imm = #-0x4f2c
   11890:      	mov	r0, r4
   11894:      	pop	{r4, pc}
   11898:      	andeq	pc, r0, r4, lsl #5
   1189c:      	push	{r3, r4, r5, r6, r7, r8, r9, r10, r11, lr}
   118a0:      	mov	r12, r0
   118a4:      	ldr	r7, [r0]
   118a8:      	mov	r0, r1
   118ac:      	mov	r8, r1
   118b0:      	mov	r10, r2
   118b4:      	mov	r11, r3
   118b8:      	ldr	r4, [r12, #0x8]
   118bc:      	bl	0xc7d0 <strlen@plt>     @ imm = #-0x50f4
   118c0:      	lsr	r7, r7, #3
   118c4:      	cmp	r7, #0
   118c8:      	mov	r9, r0
   118cc:      	popeq	{r3, r4, r5, r6, r7, r8, r9, r10, r11, pc}
   118d0:      	mov	r5, #0
   118d4:      	b	0x118e4 <wlxs_config_has_any+0x14c> @ imm = #0x8
   118d8:      	cmp	r5, r7
   118dc:      	add	r4, r4, #8
   118e0:      	beq	0x11920 <wlxs_config_has_any+0x188> @ imm = #0x38
   118e4:      	ldr	r6, [r4]
   118e8:      	mov	r1, r8
   118ec:      	mov	r2, r9
   118f0:      	add	r5, r5, #1
   118f4:      	mov	r0, r6
   118f8:      	bl	0xca88 <strncmp@plt>    @ imm = #-0x4e78
   118fc:      	cmp	r0, #0
   11900:      	bne	0x118d8 <wlxs_config_has_any+0x140> @ imm = #-0x30
   11904:      	ldr	r2, [r4, #0x4]
   11908:      	mov	r1, r6
   1190c:      	mov	r0, r10
   11910:      	add	r4, r4, #8
   11914:      	blx	r11
   11918:      	cmp	r5, r7
   1191c:      	bne	0x118e4 <wlxs_config_has_any+0x14c> @ imm = #-0x40
   11920:      	pop	{r3, r4, r5, r6, r7, r8, r9, r10, r11, pc}
   11924:      	push	{r3, r4, r5, r6, r7, r8, r9, lr}
   11928:      	mov	r9, r0
   1192c:      	ldr	r8, [r0]
   11930:      	ldr	r7, [r0, #0x8]
   11934:      	lsrs	r8, r8, #3
   11938:      	movne	r6, #0
   1193c:      	movne	r5, r6
   11940:      	beq	0x11968 <wlxs_config_has_any+0x1d0> @ imm = #0x20
   11944:      	mov	r4, r7
   11948:      	add	r5, r5, #1
   1194c:      	ldr	r0, [r4, r6]!
   11950:      	add	r6, r6, #8
   11954:      	bl	0xc728 <free@plt>       @ imm = #-0x5234
   11958:      	ldr	r0, [r4, #0x4]
   1195c:      	bl	0xc728 <free@plt>       @ imm = #-0x523c
   11960:      	cmp	r5, r8
   11964:      	bne	0x11944 <wlxs_config_has_any+0x1ac> @ imm = #-0x28
   11968:      	mov	r0, r9
   1196c:      	bl	0xc65c <wl_array_release@plt> @ imm = #-0x5318
   11970:      	mov	r0, r9
   11974:      	pop	{r3, r4, r5, r6, r7, r8, r9, lr}
   11978:      	b	0xc728 <free@plt>       @ imm = #-0x5258
   1197c:      	andeq	r0, r0, r0
   11980:      	push	{r4, r5, r6, r7}
   11984:      	vldr	s3, [r0, #72]
   11988:      	vcvt.f64.s32	d3, s3
   1198c:      	vldr	d18, [pc, #180]         @ 0x11a48 <wlxs_config_has_any+0x2b0>
   11990:      	ldr	r12, [r0, #0x2c]
   11994:      	ldr	r5, [r0, #0x34]
   11998:      	rsb	r2, r12, r2
   1199c:      	ldr	r4, [r0, #0x28]
   119a0:      	rsb	r12, r12, r5
   119a4:      	ldr	r6, [r0, #0x30]
   119a8:      	vmov	s15, r2
   119ac:      	rsb	r1, r4, r1
   119b0:      	vmov	s0, r12
   119b4:      	rsb	r5, r4, r6
   119b8:      	vcvt.f64.s32	d20, s15
   119bc:      	ldr	r7, [sp, #0x10]
   119c0:      	vmov	s2, r5
   119c4:      	vmov	s1, r1
   119c8:      	vcvt.f64.s32	d19, s0
   119cc:      	vdiv.f64	d20, d20, d19
   119d0:      	vcvt.f64.s32	d17, s1
   119d4:      	vcvt.f64.s32	d16, s2
   119d8:      	vdiv.f64	d2, d17, d16
   119dc:      	vmul.f64	d4, d3, d20
   119e0:      	vldr	s7, [r0, #64]
   119e4:      	vcvt.f64.s32	d5, s7
   119e8:      	vmla.f64	d4, d5, d2
   119ec:      	vldr	s11, [r0, #80]
   119f0:      	vcvt.f64.s32	d6, s11
   119f4:      	vadd.f64	d7, d4, d6
   119f8:      	vadd.f64	d21, d7, d18
   119fc:      	vmov	r4, r5, d21
   11a00:      	str	r4, [r3]
   11a04:      	ldr	r4, [r0, #0x4c]
   11a08:      	ldr	r2, [r0, #0x44]
   11a0c:      	ldr	r3, [r0, #0x54]
   11a10:      	vmov	s9, r4
   11a14:      	vmov	s13, r2
   11a18:      	vcvt.f64.s32	d22, s9
   11a1c:      	vmul.f64	d23, d22, d20
   11a20:      	vcvt.f64.s32	d24, s13
   11a24:      	vmla.f64	d23, d24, d2
   11a28:      	vmov	s5, r3
   11a2c:      	vcvt.f64.s32	d25, s5
   11a30:      	vadd.f64	d26, d23, d25
   11a34:      	vadd.f64	d27, d26, d18
   11a38:      	vmov	r2, r3, d27
   11a3c:      	str	r2, [r7]
   11a40:      	pop	{r4, r5, r6, r7}
   11a44:      	bx	lr
   11a48:      	andeq	r0, r0, r0
   11a4c:      	adcsmi	r0, r8, #0
   11a50:      	push	{r4, r5, r6, r7, r8, r9, r10, lr}
   11a54:      	mov	r8, r0
   11a58:      	ldr	r6, [r0, #0x5c]
   11a5c:      	sub	sp, sp, #24
   11a60:      	mov	r7, r1
   11a64:      	mov	r9, r2
   11a68:      	add	r6, r6, r1, lsl #4
   11a6c:      	ldr	r3, [r6, #0x164]
   11a70:      	tst	r3, #2
   11a74:      	bne	0x11b24 <wlxs_config_has_any+0x38c> @ imm = #0xa8
   11a78:      	tst	r3, #1
   11a7c:      	bne	0x11a90 <wlxs_config_has_any+0x2f8> @ imm = #0xc
   11a80:      	mov	r0, #0
   11a84:      	str	r0, [r6, #0x164]
   11a88:      	add	sp, sp, #24
   11a8c:      	pop	{r4, r5, r6, r7, r8, r9, r10, pc}
   11a90:      	add	r12, sp, #20
   11a94:      	ldr	r1, [r6, #0x158]
   11a98:      	ldr	r2, [r6, #0x15c]
   11a9c:      	add	r3, sp, #16
   11aa0:      	str	r12, [sp]
   11aa4:      	mov	r5, #0
   11aa8:      	bl	0x11980 <wlxs_config_has_any+0x1e8> @ imm = #-0x130
   11aac:      	ldr	r2, [sp, #0x14]
   11ab0:      	ldr	r10, [sp, #0x10]
   11ab4:      	movt	r5, #0x42b8
   11ab8:      	mov	r4, #0
   11abc:      	adds	r0, r4, r2
   11ac0:      	adc	r1, r5, r2, asr #31
   11ac4:      	adds	r2, r4, r10
   11ac8:      	adc	r3, r5, r10, asr #31
   11acc:      	vldr	d16, [pc, #252]         @ 0x11bd0 <wlxs_config_has_any+0x438>
   11ad0:      	vmov	d17, r0, r1
   11ad4:      	ldr	r1, [pc, #0xfc]         @ 0x11bd8 <wlxs_config_has_any+0x440>
   11ad8:      	mov	r0, #2
   11adc:      	vmov	d1, r2, r3
   11ae0:      	add	r1, pc, r1
   11ae4:      	vsub.f64	d0, d17, d16
   11ae8:      	vsub.f64	d2, d1, d16
   11aec:      	vstr	d0, [sp]
   11af0:      	vmov	r2, r3, d2
   11af4:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0xcda4
   11af8:      	ldr	r0, [r8, #0x8]
   11afc:      	ldr	r8, [sp, #0x14]
   11b00:      	mov	r1, r9
   11b04:      	ldr	r3, [sp, #0x10]
   11b08:      	mov	r2, r7
   11b0c:      	str	r8, [sp]
   11b10:      	bl	0x169e4 <wlxs_input_group_notify_touch_position> @ imm = #0x4ecc
   11b14:      	mov	r0, #0
   11b18:      	str	r0, [r6, #0x164]
   11b1c:      	add	sp, sp, #24
   11b20:      	pop	{r4, r5, r6, r7, r8, r9, r10, pc}
   11b24:      	ldr	r10, [r6, #0x160]
   11b28:      	add	lr, sp, #20
   11b2c:      	ldr	r1, [r6, #0x158]
   11b30:      	add	r3, sp, #16
   11b34:      	ldr	r2, [r6, #0x15c]
   11b38:      	mov	r5, #0
   11b3c:      	str	lr, [sp]
   11b40:      	movt	r5, #0x42b8
   11b44:      	bl	0x11980 <wlxs_config_has_any+0x1e8> @ imm = #-0x1cc
   11b48:      	ldr	r12, [sp, #0x10]
   11b4c:      	ldr	r3, [sp, #0x14]
   11b50:      	mov	r2, #0
   11b54:      	adds	r0, r2, r12
   11b58:      	vldr	d4, [pc, #112]          @ 0x11bd0 <wlxs_config_has_any+0x438>
   11b5c:      	adc	r1, r5, r12, asr #31
   11b60:      	adds	r4, r2, r3
   11b64:      	adc	r5, r5, r3, asr #31
   11b68:      	mov	r2, r10
   11b6c:      	vmov	d3, r0, r1
   11b70:      	ldr	r1, [pc, #0x64]         @ 0x11bdc <wlxs_config_has_any+0x444>
   11b74:      	mov	r0, #2
   11b78:      	vmov	d18, r4, r5
   11b7c:      	add	r1, pc, r1
   11b80:      	mvn	r4, r10
   11b84:      	vsub.f64	d5, d3, d4
   11b88:      	vsub.f64	d6, d18, d4
   11b8c:      	vstr	d5, [sp]
   11b90:      	vstr	d6, [sp, #8]
   11b94:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0xcd04
   11b98:      	ldr	r10, [sp, #0x14]
   11b9c:      	ldr	r0, [r8, #0x8]
   11ba0:      	mov	r1, r9
   11ba4:      	ldr	r3, [sp, #0x10]
   11ba8:      	lsr	r8, r4, #31
   11bac:      	mov	r2, r7
   11bb0:      	str	r8, [sp, #0x4]
   11bb4:      	str	r10, [sp]
   11bb8:      	bl	0x16a90 <wlxs_input_group_notify_touch> @ imm = #0x4ed0
   11bbc:      	mov	r0, #0
   11bc0:      	str	r0, [r6, #0x164]
   11bc4:      	add	sp, sp, #24
   11bc8:      	pop	{r4, r5, r6, r7, r8, r9, r10, pc}
   11bcc:      	nop
   11bd0:      	andeq	r0, r0, r0
   11bd4:      	adcsmi	r0, r8, #0
   11bd8:      	andeq	pc, r0, r0, rrx
   11bdc:      	andeq	lr, r0, r12, lsr #31
   11be0:      	push	{r4, lr}
   11be4:      	subs	r4, r0, #0
   11be8:      	beq	0x11c5c <wlxs_config_has_any+0x4c4> @ imm = #0x6c
   11bec:      	ldr	r0, [r4, #0x20]
   11bf0:      	cmp	r0, #0
   11bf4:      	beq	0x11bfc <wlxs_config_has_any+0x464> @ imm = #0x0
   11bf8:      	bl	0xc9f8 <wl_event_source_remove@plt> @ imm = #-0x5208
   11bfc:      	ldr	r0, [r4, #0x5c]
   11c00:      	cmp	r0, #0
   11c04:      	beq	0x11c14 <wlxs_config_has_any+0x47c> @ imm = #0x8
   11c08:      	bl	0xc704 <mtdev_close@plt> @ imm = #-0x550c
   11c0c:      	ldr	r0, [r4, #0x5c]
   11c10:      	bl	0xc728 <free@plt>       @ imm = #-0x54f0
   11c14:      	ldr	r0, [r4, #0x24]
   11c18:      	cmp	r0, #0
   11c1c:      	blt	0x11c2c <wlxs_config_has_any+0x494> @ imm = #0x8
   11c20:      	bl	0xc8a8 <close@plt>      @ imm = #-0x5380
   11c24:      	cmp	r0, #0
   11c28:      	bne	0x11c40 <wlxs_config_has_any+0x4a8> @ imm = #0x10
   11c2c:      	ldr	r0, [r4, #0xc]
   11c30:      	bl	0xc728 <free@plt>       @ imm = #-0x5510
   11c34:      	mov	r0, r4
   11c38:      	pop	{r4, lr}
   11c3c:      	b	0xc728 <free@plt>       @ imm = #-0x551c
   11c40:      	ldr	r1, [pc, #0x2c]         @ 0x11c74 <wlxs_config_has_any+0x4dc>
   11c44:      	mov	r0, #0
   11c48:      	ldr	r2, [r4, #0xc]
   11c4c:      	add	r1, pc, r1
   11c50:      	ldr	r3, [r4, #0x24]
   11c54:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0xcc44
   11c58:      	b	0x11c2c <wlxs_config_has_any+0x494> @ imm = #-0x34
   11c5c:      	ldr	r0, [pc, #0x14]         @ 0x11c78 <wlxs_config_has_any+0x4e0>
   11c60:      	mov	r2, #588
   11c64:      	ldr	r3, [pc, #0x10]         @ 0x11c7c <wlxs_config_has_any+0x4e4>
   11c68:      	add	r0, pc, r0
   11c6c:      	add	r1, pc, r3
   11c70:      	bl	0x1ea54 <npe_abort>     @ imm = #0xcddc
   11c74:      	andeq	lr, r0, r8, lsl pc
   11c78:      	andeq	lr, r0, r8, ror #29
   11c7c:      	strdeq	lr, pc, [r0], -r0
   11c80:      	push	{r4, r5, r6, r7, lr}
   11c84:      	mov	r4, r0
   11c88:      	ldr	r0, [r0, #0x38]
   11c8c:      	mov	r5, r1
   11c90:      	ldr	r1, [r4, #0x28]
   11c94:      	sub	sp, sp, #20
   11c98:      	add	r2, r2, r0
   11c9c:      	ldr	r6, [r4, #0x3c]
   11ca0:      	cmp	r2, r1
   11ca4:      	ldr	r12, [r4, #0x30]
   11ca8:      	add	r3, r3, r6
   11cac:      	blt	0x11cbc <wlxs_config_has_any+0x524> @ imm = #0x8
   11cb0:      	cmp	r2, r12
   11cb4:      	movlt	r1, r2
   11cb8:      	movge	r1, r12
   11cbc:      	ldr	r2, [r4, #0x2c]
   11cc0:      	str	r1, [r4, #0x38]
   11cc4:      	cmp	r3, r2
   11cc8:      	ldr	r7, [r4, #0x34]
   11ccc:      	blt	0x11cdc <wlxs_config_has_any+0x544> @ imm = #0x8
   11cd0:      	cmp	r3, r7
   11cd4:      	movlt	r2, r3
   11cd8:      	movge	r2, r7
   11cdc:      	add	lr, sp, #12
   11ce0:      	str	r2, [r4, #0x3c]
   11ce4:      	mov	r0, r4
   11ce8:      	str	lr, [sp]
   11cec:      	add	r3, sp, #8
   11cf0:      	bl	0x11980 <wlxs_config_has_any+0x1e8> @ imm = #-0x378
   11cf4:      	ldr	r1, [sp, #0xc]
   11cf8:      	mov	r3, #0
   11cfc:      	movt	r3, #0x42b8
   11d00:      	mov	r2, #0
   11d04:      	adds	r6, r2, r1
   11d08:      	adc	r7, r3, r1, asr #31
   11d0c:      	vldr	d16, [pc, #76]          @ 0x11d60 <wlxs_config_has_any+0x5c8>
   11d10:      	ldr	r12, [pc, #0x50]        @ 0x11d68 <wlxs_config_has_any+0x5d0>
   11d14:      	mov	r0, #2
   11d18:      	vmov	d17, r6, r7
   11d1c:      	ldr	r6, [sp, #0x8]
   11d20:      	add	r1, pc, r12
   11d24:      	adds	r2, r2, r6
   11d28:      	vsub.f64	d0, d17, d16
   11d2c:      	adc	r3, r3, r6, asr #31
   11d30:      	vmov	d1, r2, r3
   11d34:      	vsub.f64	d2, d1, d16
   11d38:      	vstr	d0, [sp]
   11d3c:      	vmov	r2, r3, d2
   11d40:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0xcb58
   11d44:      	ldr	r0, [r4, #0x8]
   11d48:      	mov	r1, r5
   11d4c:      	ldr	r2, [sp, #0x8]
   11d50:      	ldr	r3, [sp, #0xc]
   11d54:      	bl	0x15a20 <wlxs_input_group_notify_motion> @ imm = #0x3cc4
   11d58:      	add	sp, sp, #20
   11d5c:      	pop	{r4, r5, r6, r7, pc}
   11d60:      	andeq	r0, r0, r0
   11d64:      	adcsmi	r0, r8, #0
   11d68:      	andeq	lr, r0, r8, ror #28
   11d6c:      	ldr	r3, [r0, #0x28]
   11d70:      	str	lr, [sp, #-0x4]!
   11d74:      	cmp	r3, #0
   11d78:      	sub	sp, sp, #12
   11d7c:      	bne	0x11d98 <wlxs_config_has_any+0x600> @ imm = #0x14
   11d80:      	ldr	r1, [r0, #0x2c]
   11d84:      	cmp	r1, #0
   11d88:      	bne	0x11d98 <wlxs_config_has_any+0x600> @ imm = #0x8
   11d8c:      	ldr	r2, [r0, #0x30]
   11d90:      	cmp	r2, #0
   11d94:      	beq	0x11da0 <wlxs_config_has_any+0x608> @ imm = #0x4
   11d98:      	add	sp, sp, #12
   11d9c:      	ldr	pc, [sp], #4
   11da0:      	ldr	r12, [r0, #0x34]
   11da4:      	cmp	r12, #0
   11da8:      	bne	0x11d98 <wlxs_config_has_any+0x600> @ imm = #-0x18
   11dac:      	ldr	r1, [r0, #0x44]
   11db0:      	ldr	r3, [r0, #0x40]
   11db4:      	mul	r2, r1, r1
   11db8:      	mla	r12, r3, r3, r2
   11dbc:      	vmov	s15, r12
   11dc0:      	vcvt.f64.s32	d0, s15
   11dc4:      	vsqrt.f64	d16, d0
   11dc8:      	vcmp.f64	d16, d16
   11dcc:      	vmrs	APSR_nzcv, fpscr
   11dd0:      	bne	0x11e10 <wlxs_config_has_any+0x678> @ imm = #0x38
   11dd4:      	ldr	r2, [r0, #0x4c]
   11dd8:      	vcvt.s32.f64	s0, d16
   11ddc:      	ldr	r3, [r0, #0x48]
   11de0:      	mul	r12, r2, r2
   11de4:      	mla	r2, r3, r3, r12
   11de8:      	vstr	s0, [r0, #48]
   11dec:      	vmov	s1, r2
   11df0:      	vcvt.f64.s32	d0, s1
   11df4:      	vsqrt.f64	d1, d0
   11df8:      	vcmp.f64	d1, d1
   11dfc:      	vmrs	APSR_nzcv, fpscr
   11e00:      	bne	0x11e24 <wlxs_config_has_any+0x68c> @ imm = #0x1c
   11e04:      	vcvt.s32.f64	s3, d1
   11e08:      	vstr	s3, [r0, #52]
   11e0c:      	b	0x11d98 <wlxs_config_has_any+0x600> @ imm = #-0x7c
   11e10:      	str	r0, [sp, #0x4]
   11e14:      	bl	0xc710 <sqrt@plt>       @ imm = #-0x570c
   11e18:      	ldr	r0, [sp, #0x4]
   11e1c:      	vmov.f64	d16, d0
   11e20:      	b	0x11dd4 <wlxs_config_has_any+0x63c> @ imm = #-0x54
   11e24:      	str	r0, [sp, #0x4]
   11e28:      	bl	0xc710 <sqrt@plt>       @ imm = #-0x5720
   11e2c:      	ldr	r0, [sp, #0x4]
   11e30:      	vmov.f64	d1, d0
   11e34:      	b	0x11e04 <wlxs_config_has_any+0x66c> @ imm = #-0x38
   11e38:      	ldrb	r3, [r2, #0x58]
   11e3c:      	push	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
   11e40:      	cmp	r3, #0
   11e44:      	sub	sp, sp, #60
   11e48:      	mov	r4, r2
   11e4c:      	mov	r6, r0
   11e50:      	beq	0x122f4 <wlxs_config_has_any+0xb5c> @ imm = #0x49c
   11e54:      	ldr	r7, [r4, #0x5c]
   11e58:      	cmp	r7, #0
   11e5c:      	beq	0x12040 <wlxs_config_has_any+0x8a8> @ imm = #0x1dc
   11e60:      	ldr	r6, [r7, #0x1f8]
   11e64:      	add	r5, sp, #40
   11e68:      	ldr	r10, [pc, #0x51c]       @ 0x1238c <wlxs_config_has_any+0xbf4>
   11e6c:      	ldr	r8, [pc, #0x51c]        @ 0x12390 <wlxs_config_has_any+0xbf8>
   11e70:      	add	r9, r7, r6, lsl #4
   11e74:      	add	r11, pc, r10
   11e78:      	ldr	r2, [pc, #0x514]        @ 0x12394 <wlxs_config_has_any+0xbfc>
   11e7c:      	add	r10, pc, r8
   11e80:      	ldr	r3, [pc, #0x510]        @ 0x12398 <wlxs_config_has_any+0xc00>
   11e84:      	add	r8, r9, #344
   11e88:      	ldr	r0, [pc, #0x50c]        @ 0x1239c <wlxs_config_has_any+0xc04>
   11e8c:      	add	r12, pc, r2
   11e90:      	add	lr, pc, r3
   11e94:      	str	r12, [sp, #0x1c]
   11e98:      	add	r1, pc, r0
   11e9c:      	str	lr, [sp, #0x20]
   11ea0:      	str	r1, [sp, #0x24]
   11ea4:      	mov	r0, r7
   11ea8:      	ldr	r1, [r4, #0x24]
   11eac:      	mov	r2, r5
   11eb0:      	mov	r3, #1
   11eb4:      	bl	0xca34 <mtdev_get@plt>  @ imm = #-0x5488
   11eb8:      	cmp	r0, #0
   11ebc:      	ble	0x11f70 <wlxs_config_has_any+0x7d8> @ imm = #0xac
   11ec0:      	mov	r0, r5
   11ec4:      	bl	0x1ec60 <wlxs_timeval_to_timestamp> @ imm = #0xcd94
   11ec8:      	ldrh	r6, [sp, #48]
   11ecc:      	cmp	r6, #0
   11ed0:      	mov	r9, r0
   11ed4:      	beq	0x11f20 <wlxs_config_has_any+0x788> @ imm = #0x44
   11ed8:      	cmp	r6, #3
   11edc:      	bne	0x11ea4 <wlxs_config_has_any+0x70c> @ imm = #-0x40
   11ee0:      	ldrh	r2, [sp, #50]
   11ee4:      	sub	r12, r2, #47
   11ee8:      	cmp	r12, #10
   11eec:      	addls	pc, pc, r12, lsl #2
   11ef0:      	b	0x11ea4 <wlxs_config_has_any+0x70c> @ imm = #-0x54
   11ef4:      	b	0x12014 <wlxs_config_has_any+0x87c> @ imm = #0x118
   11ef8:      	b	0x11ea4 <wlxs_config_has_any+0x70c> @ imm = #-0x5c
   11efc:      	b	0x11ea4 <wlxs_config_has_any+0x70c> @ imm = #-0x60
   11f00:      	b	0x11ea4 <wlxs_config_has_any+0x70c> @ imm = #-0x64
   11f04:      	b	0x11ea4 <wlxs_config_has_any+0x70c> @ imm = #-0x68
   11f08:      	b	0x11ea4 <wlxs_config_has_any+0x70c> @ imm = #-0x6c
   11f0c:      	b	0x11fec <wlxs_config_has_any+0x854> @ imm = #0xd8
   11f10:      	b	0x11fc4 <wlxs_config_has_any+0x82c> @ imm = #0xac
   11f14:      	b	0x11ea4 <wlxs_config_has_any+0x70c> @ imm = #-0x78
   11f18:      	b	0x11ea4 <wlxs_config_has_any+0x70c> @ imm = #-0x7c
   11f1c:      	b	0x11f7c <wlxs_config_has_any+0x7e4> @ imm = #0x58
   11f20:      	ldrh	r6, [sp, #50]
   11f24:      	cmp	r6, #0
   11f28:      	bne	0x11ea4 <wlxs_config_has_any+0x70c> @ imm = #-0x8c
   11f2c:      	mov	r1, r6
   11f30:      	mov	r0, r4
   11f34:      	mov	r2, r9
   11f38:      	add	r6, r6, #1
   11f3c:      	bl	0x11a50 <wlxs_config_has_any+0x2b8> @ imm = #-0x4f4
   11f40:      	cmp	r6, #10
   11f44:      	bne	0x11f2c <wlxs_config_has_any+0x794> @ imm = #-0x20
   11f48:      	ldr	r0, [r4, #0x8]
   11f4c:      	bl	0x16c0c <wlxs_input_group_notify_touch_frame> @ imm = #0x4cb8
   11f50:      	b	0x11ea4 <wlxs_config_has_any+0x70c> @ imm = #-0xb4
   11f54:      	orrs	r3, r9, r8
   11f58:      	beq	0x11f70 <wlxs_config_has_any+0x7d8> @ imm = #0x10
   11f5c:      	mov	r0, r4
   11f60:      	mov	r1, r7
   11f64:      	mov	r2, r9
   11f68:      	mov	r3, r8
   11f6c:      	bl	0x11c80 <wlxs_config_has_any+0x4e8> @ imm = #-0x2f4
   11f70:      	mov	r0, #1
   11f74:      	add	sp, sp, #60
   11f78:      	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}
   11f7c:      	mov	r0, #2
   11f80:      	ldr	r1, [sp, #0x1c]
   11f84:      	ldr	r2, [sp, #0x34]
   11f88:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0xc910
   11f8c:      	ldr	r0, [r8, #0x8]
   11f90:      	ldr	r3, [sp, #0x34]
   11f94:      	cmp	r0, r3
   11f98:      	beq	0x11ea4 <wlxs_config_has_any+0x70c> @ imm = #-0xfc
   11f9c:      	mov	r2, r9
   11fa0:      	ldr	r1, [r7, #0x1f8]
   11fa4:      	mov	r0, r4
   11fa8:      	bl	0x11a50 <wlxs_config_has_any+0x2b8> @ imm = #-0x560
   11fac:      	ldr	r1, [sp, #0x34]
   11fb0:      	ldr	r9, [r8, #0xc]
   11fb4:      	str	r1, [r8, #0x8]
   11fb8:      	orr	r6, r9, #2
   11fbc:      	str	r6, [r8, #0xc]
   11fc0:      	b	0x11ea4 <wlxs_config_has_any+0x70c> @ imm = #-0x124
   11fc4:      	mov	r0, #2
   11fc8:      	ldr	r2, [sp, #0x34]
   11fcc:      	mov	r1, r11
   11fd0:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0xc8c8
   11fd4:      	ldr	r2, [sp, #0x34]
   11fd8:      	ldr	r12, [r8, #0xc]
   11fdc:      	str	r2, [r8, #0x4]
   11fe0:      	orr	r0, r12, #1
   11fe4:      	str	r0, [r8, #0xc]
   11fe8:      	b	0x11ea4 <wlxs_config_has_any+0x70c> @ imm = #-0x14c
   11fec:      	mov	r1, r10
   11ff0:      	mov	r0, #2
   11ff4:      	ldr	r2, [sp, #0x34]
   11ff8:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0xc8a0
   11ffc:      	ldr	r1, [sp, #0x34]
   12000:      	ldr	r3, [r8, #0xc]
   12004:      	str	r1, [r8]
   12008:      	orr	r9, r3, #1
   1200c:      	str	r9, [r8, #0xc]
   12010:      	b	0x11ea4 <wlxs_config_has_any+0x70c> @ imm = #-0x174
   12014:      	ldr	r2, [sp, #0x34]
   12018:      	mov	r0, #2
   1201c:      	ldr	r1, [sp, #0x20]
   12020:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0xc878
   12024:      	ldr	r2, [sp, #0x34]
   12028:      	cmp	r2, #9
   1202c:      	bgt	0x12378 <wlxs_config_has_any+0xbe0> @ imm = #0x344
   12030:      	add	r8, r7, r2, lsl #4
   12034:      	str	r2, [r7, #0x1f8]
   12038:      	add	r8, r8, #344
   1203c:      	b	0x11ea4 <wlxs_config_has_any+0x70c> @ imm = #-0x1a0
   12040:      	add	r10, sp, #40
   12044:      	mov	r8, r7
   12048:      	mov	r9, r7
   1204c:      	mov	r0, r6
   12050:      	mov	r1, r10
   12054:      	mov	r2, #16
   12058:      	bl	0xc734 <read@plt>       @ imm = #-0x592c
   1205c:      	cmp	r0, #16
   12060:      	bne	0x11f54 <wlxs_config_has_any+0x7bc> @ imm = #-0x114
   12064:      	mov	r0, r10
   12068:      	bl	0x1ec60 <wlxs_timeval_to_timestamp> @ imm = #0xcbf0
   1206c:      	ldrh	r3, [sp, #48]
   12070:      	cmp	r3, #2
   12074:      	mov	r7, r0
   12078:      	beq	0x12248 <wlxs_config_has_any+0xab0> @ imm = #0x1c8
   1207c:      	cmp	r3, #3
   12080:      	beq	0x12228 <wlxs_config_has_any+0xa90> @ imm = #0x1a0
   12084:      	cmp	r3, #1
   12088:      	bne	0x1204c <wlxs_config_has_any+0x8b4> @ imm = #-0x44
   1208c:      	orrs	r3, r8, r9
   12090:      	bne	0x122dc <wlxs_config_has_any+0xb44> @ imm = #0x244
   12094:      	ldrh	r2, [sp, #50]
   12098:      	sub	lr, r2, #256
   1209c:      	cmp	lr, #81
   120a0:      	addls	pc, pc, lr, lsl #2
   120a4:      	b	0x1220c <wlxs_config_has_any+0xa74> @ imm = #0x160
   120a8:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0x140
   120ac:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0x13c
   120b0:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0x138
   120b4:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0x134
   120b8:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0x130
   120bc:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0x12c
   120c0:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0x128
   120c4:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0x124
   120c8:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0x120
   120cc:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0x11c
   120d0:      	b	0x1220c <wlxs_config_has_any+0xa74> @ imm = #0x134
   120d4:      	b	0x1220c <wlxs_config_has_any+0xa74> @ imm = #0x130
   120d8:      	b	0x1220c <wlxs_config_has_any+0xa74> @ imm = #0x12c
   120dc:      	b	0x1220c <wlxs_config_has_any+0xa74> @ imm = #0x128
   120e0:      	b	0x1220c <wlxs_config_has_any+0xa74> @ imm = #0x124
   120e4:      	b	0x1220c <wlxs_config_has_any+0xa74> @ imm = #0x120
   120e8:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0x100
   120ec:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0xfc
   120f0:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0xf8
   120f4:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0xf4
   120f8:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0xf0
   120fc:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0xec
   12100:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0xe8
   12104:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0xe4
   12108:      	b	0x1220c <wlxs_config_has_any+0xa74> @ imm = #0xfc
   1210c:      	b	0x1220c <wlxs_config_has_any+0xa74> @ imm = #0xf8
   12110:      	b	0x1220c <wlxs_config_has_any+0xa74> @ imm = #0xf4
   12114:      	b	0x1220c <wlxs_config_has_any+0xa74> @ imm = #0xf0
   12118:      	b	0x1220c <wlxs_config_has_any+0xa74> @ imm = #0xec
   1211c:      	b	0x1220c <wlxs_config_has_any+0xa74> @ imm = #0xe8
   12120:      	b	0x1220c <wlxs_config_has_any+0xa74> @ imm = #0xe4
   12124:      	b	0x1220c <wlxs_config_has_any+0xa74> @ imm = #0xe0
   12128:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0xc0
   1212c:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0xbc
   12130:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0xb8
   12134:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0xb4
   12138:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0xb0
   1213c:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0xac
   12140:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0xa8
   12144:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0xa4
   12148:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0xa0
   1214c:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0x9c
   12150:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0x98
   12154:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0x94
   12158:      	b	0x1220c <wlxs_config_has_any+0xa74> @ imm = #0xac
   1215c:      	b	0x1220c <wlxs_config_has_any+0xa74> @ imm = #0xa8
   12160:      	b	0x1220c <wlxs_config_has_any+0xa74> @ imm = #0xa4
   12164:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0x84
   12168:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0x80
   1216c:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0x7c
   12170:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0x78
   12174:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0x74
   12178:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0x70
   1217c:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0x6c
   12180:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0x68
   12184:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0x64
   12188:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0x60
   1218c:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0x5c
   12190:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0x58
   12194:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0x54
   12198:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0x50
   1219c:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0x4c
   121a0:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0x48
   121a4:      	b	0x1220c <wlxs_config_has_any+0xa74> @ imm = #0x60
   121a8:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0x40
   121ac:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0x3c
   121b0:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0x38
   121b4:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0x34
   121b8:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0x30
   121bc:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0x2c
   121c0:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0x28
   121c4:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0x24
   121c8:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0x20
   121cc:      	b	0x1220c <wlxs_config_has_any+0xa74> @ imm = #0x38
   121d0:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0x18
   121d4:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0x14
   121d8:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0x10
   121dc:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0xc
   121e0:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0x8
   121e4:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0x4
   121e8:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #0x0
   121ec:      	b	0x121f0 <wlxs_config_has_any+0xa58> @ imm = #-0x4
   121f0:      	ldr	r0, [r4, #0x8]
   121f4:      	mov	r1, r7
   121f8:      	ldr	r3, [sp, #0x34]
   121fc:      	mov	r8, #0
   12200:      	bl	0x15ad8 <wlxs_input_group_notify_button> @ imm = #0x38d0
   12204:      	mov	r9, r8
   12208:      	b	0x1204c <wlxs_config_has_any+0x8b4> @ imm = #-0x1c4
   1220c:      	ldr	r0, [r4, #0x8]
   12210:      	mov	r1, r7
   12214:      	ldr	r3, [sp, #0x34]
   12218:      	mov	r8, #0
   1221c:      	bl	0x16130 <wlxs_input_group_notify_key> @ imm = #0x3f0c
   12220:      	mov	r9, r8
   12224:      	b	0x1204c <wlxs_config_has_any+0x8b4> @ imm = #-0x1e0
   12228:      	ldrh	r0, [sp, #50]
   1222c:      	cmp	r0, #0
   12230:      	beq	0x122cc <wlxs_config_has_any+0xb34> @ imm = #0x94
   12234:      	cmp	r0, #1
   12238:      	ldreq	r1, [sp, #0x34]
   1223c:      	ldreq	r2, [r4, #0x3c]
   12240:      	rsbeq	r8, r2, r1
   12244:      	b	0x1204c <wlxs_config_has_any+0x8b4> @ imm = #-0x200
   12248:      	ldrh	r11, [sp, #50]
   1224c:      	cmp	r11, #8
   12250:      	addls	pc, pc, r11, lsl #2
   12254:      	b	0x1204c <wlxs_config_has_any+0x8b4> @ imm = #-0x210
   12258:      	b	0x122c0 <wlxs_config_has_any+0xb28> @ imm = #0x60
   1225c:      	b	0x122b4 <wlxs_config_has_any+0xb1c> @ imm = #0x50
   12260:      	b	0x1204c <wlxs_config_has_any+0x8b4> @ imm = #-0x21c
   12264:      	b	0x1204c <wlxs_config_has_any+0x8b4> @ imm = #-0x220
   12268:      	b	0x1204c <wlxs_config_has_any+0x8b4> @ imm = #-0x224
   1226c:      	b	0x1204c <wlxs_config_has_any+0x8b4> @ imm = #-0x228
   12270:      	b	0x12298 <wlxs_config_has_any+0xb00> @ imm = #0x20
   12274:      	b	0x1204c <wlxs_config_has_any+0x8b4> @ imm = #-0x230
   12278:      	b	0x1227c <wlxs_config_has_any+0xae4> @ imm = #-0x4
   1227c:      	ldr	r3, [sp, #0x34]
   12280:      	mov	r1, r0
   12284:      	mov	r2, #0
   12288:      	ldr	r0, [r4, #0x8]
   1228c:      	lsl	r3, r3, #8
   12290:      	bl	0x15c94 <wlxs_input_group_notify_axis> @ imm = #0x39fc
   12294:      	b	0x1204c <wlxs_config_has_any+0x8b4> @ imm = #-0x250
   12298:      	ldr	lr, [sp, #0x34]
   1229c:      	mov	r1, r0
   122a0:      	mov	r2, #1
   122a4:      	ldr	r0, [r4, #0x8]
   122a8:      	lsl	r3, lr, #8
   122ac:      	bl	0x15c94 <wlxs_input_group_notify_axis> @ imm = #0x39e0
   122b0:      	b	0x1204c <wlxs_config_has_any+0x8b4> @ imm = #-0x26c
   122b4:      	ldr	r0, [sp, #0x34]
   122b8:      	add	r8, r8, r0
   122bc:      	b	0x1204c <wlxs_config_has_any+0x8b4> @ imm = #-0x278
   122c0:      	ldr	r1, [sp, #0x34]
   122c4:      	add	r9, r9, r1
   122c8:      	b	0x1204c <wlxs_config_has_any+0x8b4> @ imm = #-0x284
   122cc:      	ldr	r12, [sp, #0x34]
   122d0:      	ldr	r5, [r4, #0x38]
   122d4:      	rsb	r9, r5, r12
   122d8:      	b	0x1204c <wlxs_config_has_any+0x8b4> @ imm = #-0x294
   122dc:      	mov	r2, r9
   122e0:      	mov	r3, r8
   122e4:      	mov	r0, r4
   122e8:      	mov	r1, r7
   122ec:      	bl	0x11c80 <wlxs_config_has_any+0x4e8> @ imm = #-0x674
   122f0:      	b	0x12094 <wlxs_config_has_any+0x8fc> @ imm = #-0x264
   122f4:      	ldr	r0, [r2, #0x8]
   122f8:      	ldr	r1, [r0, #0x18]
   122fc:      	ldr	r2, [r0, #0x20]
   12300:      	cmp	r1, r2
   12304:      	bge	0x11e54 <wlxs_config_has_any+0x6bc> @ imm = #-0x4b8
   12308:      	ldr	r12, [r0, #0x1c]
   1230c:      	ldr	r7, [r0, #0x24]
   12310:      	cmp	r12, r7
   12314:      	bge	0x11e54 <wlxs_config_has_any+0x6bc> @ imm = #-0x4c8
   12318:      	ldr	r5, [r4, #0x44]
   1231c:      	rsb	r8, r1, r2
   12320:      	ldr	lr, [r4, #0x48]
   12324:      	rsb	r9, r12, r7
   12328:      	str	r1, [r4, #0x50]
   1232c:      	sub	r3, r8, #1
   12330:      	ldr	r2, [r4, #0xc]
   12334:      	sub	r10, r9, #1
   12338:      	str	r3, [r4, #0x40]
   1233c:      	mov	r0, #2
   12340:      	str	r10, [r4, #0x4c]
   12344:      	mov	r11, #1
   12348:      	str	r10, [sp, #0x8]
   1234c:      	str	r12, [r4, #0x54]
   12350:      	stm	sp, {r5, lr}
   12354:      	ldr	r5, [pc, #0x44]         @ 0x123a0 <wlxs_config_has_any+0xc08>
   12358:      	str	r1, [sp, #0xc]
   1235c:      	str	r12, [sp, #0x10]
   12360:      	add	r1, pc, r5
   12364:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0xc534
   12368:      	mov	r0, r4
   1236c:      	strb	r11, [r4, #0x58]
   12370:      	bl	0x11d6c <wlxs_config_has_any+0x5d4> @ imm = #-0x60c
   12374:      	b	0x11e54 <wlxs_config_has_any+0x6bc> @ imm = #-0x528
   12378:      	mov	r0, #0
   1237c:      	ldr	r1, [sp, #0x24]
   12380:      	mov	r3, #10
   12384:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0xc514
   12388:      	b	0x11ea4 <wlxs_config_has_any+0x70c> @ imm = #-0x4ec
   1238c:      	strheq	lr, [r0], -r4
   12390:      	andeq	lr, r0, r0, lsr #27
   12394:      	andeq	lr, r0, r12, ror sp
   12398:      	andeq	lr, r0, r8, lsr sp
   1239c:      	andeq	lr, r0, r12, lsr sp
   123a0:      	andeq	lr, r0, r8, lsr r8
   123a4:      	push	{r4, r5, r6, r7, r8, r9, r10, lr}
   123a8:      	sub	sp, sp, #488
   123ac:      	mov	r10, r0
   123b0:      	mov	r0, r1
   123b4:      	mov	r5, #0
   123b8:      	str	r5, [sp, #0x8]
   123bc:      	str	r5, [sp, #0xc]
   123c0:      	add	r6, sp, #40
   123c4:      	str	r5, [sp, #0x10]
   123c8:      	str	r5, [sp, #0x14]
   123cc:      	str	r5, [sp, #0x18]
   123d0:      	str	r5, [sp, #0x1c]
   123d4:      	str	r5, [sp, #0x20]
   123d8:      	str	r5, [sp, #0x24]
   123dc:      	bl	0xc71c <wl_display_get_event_loop@plt> @ imm = #-0x5cc8
   123e0:      	mov	r1, r5
   123e4:      	mov	r2, #88
   123e8:      	mov	r4, r0
   123ec:      	mov	r0, r6
   123f0:      	bl	0xc680 <memset@plt>     @ imm = #-0x5d78
   123f4:      	mov	r2, r6
   123f8:      	ldr	r1, [r10, #0x24]
   123fc:      	mov	r0, #3
   12400:      	bl	0xca10 <__fxstat@plt>   @ imm = #-0x59f8
   12404:      	cmp	r0, r5
   12408:      	blt	0x1275c <wlxs_config_has_any+0xfc4> @ imm = #0x34c
   1240c:      	movw	r1, #0x4506
   12410:      	ldr	r0, [r10, #0x24]
   12414:      	movt	r1, #0x8100
   12418:      	add	r2, sp, #232
   1241c:      	bl	0xc7b8 <ioctl@plt>      @ imm = #-0x5c6c
   12420:      	cmp	r0, #0
   12424:      	blt	0x12710 <wlxs_config_has_any+0xf78> @ imm = #0x2e4
   12428:      	movw	r1, #0x4520
   1242c:      	ldr	r0, [r10, #0x24]
   12430:      	movt	r1, #0x8020
   12434:      	add	r2, sp, #8
   12438:      	bl	0xc7b8 <ioctl@plt>      @ imm = #-0x5c88
   1243c:      	cmp	r0, #0
   12440:      	blt	0x12710 <wlxs_config_has_any+0xf78> @ imm = #0x2c8
   12444:      	ldrb	r9, [sp, #0x8]
   12448:      	ldrd	r2, r3, [sp, #72]
   1244c:      	asr	r7, r9, #3
   12450:      	tst	r7, #1
   12454:      	strd	r2, r3, [r10, #16]
   12458:      	bne	0x12688 <wlxs_config_has_any+0xef0> @ imm = #0x228
   1245c:      	asr	r12, r9, #2
   12460:      	tst	r12, #1
   12464:      	ldrne	r2, [r10, #0x18]
   12468:      	orrne	r2, r2, #1
   1246c:      	strne	r2, [r10, #0x18]
   12470:      	tst	r9, #2
   12474:      	beq	0x124e4 <wlxs_config_has_any+0xd4c> @ imm = #0x68
   12478:      	orr	lr, r12, r7
   1247c:      	tst	lr, #1
   12480:      	beq	0x12588 <wlxs_config_has_any+0xdf0> @ imm = #0x100
   12484:      	movw	r1, #0x4521
   12488:      	ldr	r0, [r10, #0x24]
   1248c:      	movt	r1, #0x8061
   12490:      	add	r2, sp, #132
   12494:      	bl	0xc7b8 <ioctl@plt>      @ imm = #-0x5ce4
   12498:      	cmp	r0, #0
   1249c:      	blt	0x126f8 <wlxs_config_has_any+0xf60> @ imm = #0x254
   124a0:      	mov	r3, #0
   124a4:      	b	0x124b0 <wlxs_config_has_any+0xd18> @ imm = #0x4
   124a8:      	cmp	r3, #256
   124ac:      	beq	0x124dc <wlxs_config_has_any+0xd44> @ imm = #0x28
   124b0:      	add	r1, sp, #488
   124b4:      	and	r2, r3, #7
   124b8:      	add	r0, r1, r3, asr #3
   124bc:      	add	r3, r3, #1
   124c0:      	ldrb	r8, [r0, #-0x164]
   124c4:      	asr	r9, r8, r2
   124c8:      	tst	r9, #1
   124cc:      	beq	0x124a8 <wlxs_config_has_any+0xd10> @ imm = #-0x2c
   124d0:      	ldr	r12, [r10, #0x18]
   124d4:      	orr	lr, r12, #2
   124d8:      	str	lr, [r10, #0x18]
   124dc:      	ldrb	r5, [sp, #0x8]
   124e0:      	asr	r7, r5, #3
   124e4:      	tst	r7, #1
   124e8:      	bne	0x1259c <wlxs_config_has_any+0xe04> @ imm = #0xac
   124ec:      	ldrb	lr, [r10, #0x58]
   124f0:      	cmp	lr, #0
   124f4:      	bne	0x12658 <wlxs_config_has_any+0xec0> @ imm = #0x15c
   124f8:      	ldr	r0, [r10, #0x8]
   124fc:      	mov	r1, r10
   12500:      	bl	0x13b04 <wlxs_input_group_add> @ imm = #0x15fc
   12504:      	cmp	r0, #0
   12508:      	beq	0x126f0 <wlxs_config_has_any+0xf58> @ imm = #0x1e0
   1250c:      	mov	r0, r4
   12510:      	ldr	r4, [pc, #0x260]        @ 0x12778 <wlxs_config_has_any+0xfe0>
   12514:      	ldr	r1, [r10, #0x24]
   12518:      	mov	r2, #1
   1251c:      	add	r3, pc, r4
   12520:      	str	r10, [sp]
   12524:      	bl	0xc620 <wl_event_loop_add_fd@plt> @ imm = #-0x5f0c
   12528:      	ldrd	r4, r5, [r10, #16]
   1252c:      	ldr	r1, [r10, #0x18]
   12530:      	ldr	r2, [r10, #0xc]
   12534:      	bic	r9, r5, #4080
   12538:      	lsr	r7, r4, #12
   1253c:      	lsr	r6, r4, #8
   12540:      	orr	r8, r7, r5, lsl #20
   12544:      	orr	r12, r6, r5, lsl #24
   12548:      	str	r1, [sp, #0x4]
   1254c:      	ubfx	r7, r12, #0x0, #0xc
   12550:      	ldr	r1, [pc, #0x224]        @ 0x1277c <wlxs_config_has_any+0xfe4>
   12554:      	bic	r5, r8, #255
   12558:      	uxtb	r4, r4
   1255c:      	bic	r3, r9, #15
   12560:      	orr	r8, r5, r4
   12564:      	orr	r3, r3, r7
   12568:      	str	r8, [sp]
   1256c:      	add	r1, pc, r1
   12570:      	str	r0, [r10, #0x20]
   12574:      	mov	r0, #2
   12578:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0xc320
   1257c:      	mov	r0, #0
   12580:      	add	sp, sp, #488
   12584:      	pop	{r4, r5, r6, r7, r8, r9, r10, pc}
   12588:      	ldr	r5, [r10, #0x18]
   1258c:      	tst	r7, #1
   12590:      	orr	r6, r5, #2
   12594:      	str	r6, [r10, #0x18]
   12598:      	beq	0x124ec <wlxs_config_has_any+0xd54> @ imm = #-0xb4
   1259c:      	ldr	r6, [pc, #0x1dc]        @ 0x12780 <wlxs_config_has_any+0xfe8>
   125a0:      	mov	r0, #1
   125a4:      	mov	r1, #508
   125a8:      	mov	r3, #472
   125ac:      	add	r2, pc, r6
   125b0:      	bl	0x1eb6c <wcalloc_real>  @ imm = #0xc5b4
   125b4:      	cmp	r0, #0
   125b8:      	mov	r2, r0
   125bc:      	str	r0, [r10, #0x5c]
   125c0:      	beq	0x12664 <wlxs_config_has_any+0xecc> @ imm = #0x9c
   125c4:      	ldr	r1, [r10, #0x24]
   125c8:      	bl	0xc7c4 <mtdev_open@plt> @ imm = #-0x5e0c
   125cc:      	subs	r2, r0, #0
   125d0:      	bne	0x12664 <wlxs_config_has_any+0xecc> @ imm = #0x8c
   125d4:      	ldr	r0, [r10, #0x5c]
   125d8:      	mvn	r8, #0
   125dc:      	add	r9, r0, r2
   125e0:      	add	r2, r2, #16
   125e4:      	cmp	r2, #160
   125e8:      	str	r8, [r9, #0x160]
   125ec:      	bne	0x125dc <wlxs_config_has_any+0xe44> @ imm = #-0x18
   125f0:      	mov	r1, #53
   125f4:      	bl	0xcab8 <mtdev_get_abs_minimum@plt> @ imm = #-0x5b44
   125f8:      	mov	r1, #53
   125fc:      	str	r0, [r10, #0x28]
   12600:      	ldr	r0, [r10, #0x5c]
   12604:      	bl	0xc788 <mtdev_get_abs_maximum@plt> @ imm = #-0x5e84
   12608:      	mov	r1, #54
   1260c:      	str	r0, [r10, #0x30]
   12610:      	ldr	r0, [r10, #0x5c]
   12614:      	bl	0xcab8 <mtdev_get_abs_minimum@plt> @ imm = #-0x5b64
   12618:      	mov	r1, #54
   1261c:      	str	r0, [r10, #0x2c]
   12620:      	ldr	r0, [r10, #0x5c]
   12624:      	bl	0xc788 <mtdev_get_abs_maximum@plt> @ imm = #-0x5ea4
   12628:      	ldr	r3, [pc, #0x154]        @ 0x12784 <wlxs_config_has_any+0xfec>
   1262c:      	ldr	r2, [r10, #0xc]
   12630:      	add	r1, pc, r3
   12634:      	str	r0, [r10, #0x34]
   12638:      	mov	r0, #2
   1263c:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0xc25c
   12640:      	ldrb	lr, [r10, #0x58]
   12644:      	ldr	r0, [r10, #0x18]
   12648:      	cmp	lr, #0
   1264c:      	orr	r12, r0, #4
   12650:      	str	r12, [r10, #0x18]
   12654:      	beq	0x124f8 <wlxs_config_has_any+0xd60> @ imm = #-0x164
   12658:      	mov	r0, r10
   1265c:      	bl	0x11d6c <wlxs_config_has_any+0x5d4> @ imm = #-0x8f8
   12660:      	b	0x124f8 <wlxs_config_has_any+0xd60> @ imm = #-0x170
   12664:      	ldr	r1, [pc, #0x11c]        @ 0x12788 <wlxs_config_has_any+0xff0>
   12668:      	mov	r0, #0
   1266c:      	add	r1, pc, r1
   12670:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0xc228
   12674:      	ldr	r0, [r10, #0x5c]
   12678:      	bl	0xc728 <free@plt>       @ imm = #-0x5f58
   1267c:      	mov	r2, #0
   12680:      	str	r2, [r10, #0x5c]
   12684:      	b	0x124ec <wlxs_config_has_any+0xd54> @ imm = #-0x1a0
   12688:      	add	r7, sp, #132
   1268c:      	movw	r1, #0x4540
   12690:      	ldr	r0, [r10, #0x24]
   12694:      	movt	r1, #0x8018
   12698:      	mov	r2, r7
   1269c:      	bl	0xc7b8 <ioctl@plt>      @ imm = #-0x5eec
   126a0:      	cmp	r0, #0
   126a4:      	blt	0x1272c <wlxs_config_has_any+0xf94> @ imm = #0x80
   126a8:      	ldr	r2, [sp, #0x88]
   126ac:      	ldr	r3, [sp, #0x8c]
   126b0:      	str	r2, [r10, #0x28]
   126b4:      	str	r3, [r10, #0x30]
   126b8:      	mov	r2, r7
   126bc:      	movw	r1, #0x4541
   126c0:      	ldr	r0, [r10, #0x24]
   126c4:      	movt	r1, #0x8018
   126c8:      	bl	0xc7b8 <ioctl@plt>      @ imm = #-0x5f18
   126cc:      	cmp	r0, #0
   126d0:      	blt	0x12744 <wlxs_config_has_any+0xfac> @ imm = #0x6c
   126d4:      	ldr	r2, [sp, #0x88]
   126d8:      	ldr	r0, [sp, #0x8c]
   126dc:      	str	r2, [r10, #0x2c]
   126e0:      	str	r0, [r10, #0x34]
   126e4:      	ldrb	r9, [sp, #0x8]
   126e8:      	asr	r7, r9, #3
   126ec:      	b	0x1245c <wlxs_config_has_any+0xcc4> @ imm = #-0x298
   126f0:      	mvn	r0, #0
   126f4:      	b	0x12580 <wlxs_config_has_any+0xde8> @ imm = #-0x17c
   126f8:      	ldr	r7, [pc, #0x8c]         @ 0x1278c <wlxs_config_has_any+0xff4>
   126fc:      	mov	r0, #0
   12700:      	ldr	r2, [r10, #0xc]
   12704:      	add	r1, pc, r7
   12708:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0xc190
   1270c:      	b	0x124a0 <wlxs_config_has_any+0xd08> @ imm = #-0x274
   12710:      	ldr	r2, [r10, #0xc]
   12714:      	mov	r0, #0
   12718:      	ldr	r10, [pc, #0x70]        @ 0x12790 <wlxs_config_has_any+0xff8>
   1271c:      	add	r1, pc, r10
   12720:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0xc178
   12724:      	mvn	r0, #0
   12728:      	b	0x12580 <wlxs_config_has_any+0xde8> @ imm = #-0x1b0
   1272c:      	ldr	r1, [pc, #0x60]         @ 0x12794 <wlxs_config_has_any+0xffc>
   12730:      	mov	r0, r5
   12734:      	mov	r2, r5
   12738:      	add	r1, pc, r1
   1273c:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0xc15c
   12740:      	b	0x126b8 <wlxs_config_has_any+0xf20> @ imm = #-0x90
   12744:      	ldr	r8, [pc, #0x4c]         @ 0x12798 <wlxs_config_has_any+0x1000>
   12748:      	mov	r0, #0
   1274c:      	mov	r2, #1
   12750:      	add	r1, pc, r8
   12754:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0xc144
   12758:      	b	0x126e4 <wlxs_config_has_any+0xf4c> @ imm = #-0x7c
   1275c:      	ldr	lr, [pc, #0x38]         @ 0x1279c <wlxs_config_has_any+0x1004>
   12760:      	mov	r0, r5
   12764:      	ldr	r2, [r10, #0xc]
   12768:      	add	r1, pc, lr
   1276c:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0xc12c
   12770:      	mvn	r0, #0
   12774:      	b	0x12580 <wlxs_config_has_any+0xde8> @ imm = #-0x1fc
   12778:      	<unknown>
   1277c:      	andeq	lr, r0, r12, ror #14
   12780:      	strheq	lr, [r0], -r0
   12784:      	andeq	lr, r0, r12, asr r6
   12788:      	andeq	lr, r0, r4, asr #12
   1278c:      	andeq	lr, r0, r12, ror #10
   12790:      	andeq	lr, r0, r8, lsr #10
   12794:      	andeq	lr, r0, r4, lsr #10
   12798:      	andeq	lr, r0, r12, lsl #10
   1279c:      	andeq	lr, r0, r12, asr #9
   127a0:      	push	{r3, r4, r5, lr}
   127a4:      	mov	r1, #2048
   127a8:      	ldr	r5, [r0]
   127ac:      	mov	r4, r0
   127b0:      	ldr	r0, [r5, #0xc]
   127b4:      	bl	0xc4ac <open@plt>       @ imm = #-0x6310
   127b8:      	cmp	r0, #0
   127bc:      	str	r0, [r5, #0x24]
   127c0:      	blt	0x127ec <wlxs_config_has_any+0x1054> @ imm = #0x24
   127c4:      	ldm	r4, {r0, r1}
   127c8:      	bl	0x123a4 <wlxs_config_has_any+0xc0c> @ imm = #-0x42c
   127cc:      	cmn	r0, #1
   127d0:      	beq	0x1284c <wlxs_config_has_any+0x10b4> @ imm = #0x74
   127d4:      	ldr	r0, [r4, #0x8]
   127d8:      	bl	0xc9f8 <wl_event_source_remove@plt> @ imm = #-0x5de8
   127dc:      	mov	r0, r4
   127e0:      	bl	0xc728 <free@plt>       @ imm = #-0x60c0
   127e4:      	mov	r0, #1
   127e8:      	pop	{r3, r4, r5, pc}
   127ec:      	ldr	r2, [r4]
   127f0:      	mov	r0, #2
   127f4:      	ldr	r1, [pc, #0x64]         @ 0x12860 <wlxs_config_has_any+0x10c8>
   127f8:      	ldr	r2, [r2, #0xc]
   127fc:      	add	r1, pc, r1
   12800:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0xc098
   12804:      	ldr	r0, [r4, #0x8]
   12808:      	mov	r1, #1000
   1280c:      	bl	0xc8c0 <wl_event_source_timer_update@plt> @ imm = #-0x5f54
   12810:      	cmp	r0, #0
   12814:      	beq	0x127e4 <wlxs_config_has_any+0x104c> @ imm = #-0x38
   12818:      	ldr	r12, [r4]
   1281c:      	mov	r0, #0
   12820:      	ldr	lr, [pc, #0x3c]         @ 0x12864 <wlxs_config_has_any+0x10cc>
   12824:      	ldr	r2, [r12, #0xc]
   12828:      	add	r1, pc, lr
   1282c:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0xc06c
   12830:      	ldr	r0, [r4]
   12834:      	bl	0x11be0 <wlxs_config_has_any+0x448> @ imm = #-0xc5c
   12838:      	ldr	r0, [r4, #0x8]
   1283c:      	bl	0xc9f8 <wl_event_source_remove@plt> @ imm = #-0x5e4c
   12840:      	mov	r0, r4
   12844:      	bl	0xc728 <free@plt>       @ imm = #-0x6124
   12848:      	b	0x127e4 <wlxs_config_has_any+0x104c> @ imm = #-0x6c
   1284c:      	ldr	r0, [r4]
   12850:      	bl	0x11be0 <wlxs_config_has_any+0x448> @ imm = #-0xc78
   12854:      	mov	r3, #0
   12858:      	str	r3, [r4]
   1285c:      	b	0x127d4 <wlxs_config_has_any+0x103c> @ imm = #-0x90
   12860:      	andeq	lr, r0, r4, lsl #10
   12864:      	andeq	lr, r0, r0, lsl #10
   12868:      	push	{r4, r5, r6, r7, r8, r9, r10, lr}
   1286c:      	mov	r6, r0
   12870:      	ldr	r5, [pc, #0xb4]         @ 0x1292c <wlxs_config_has_any+0x1194>
   12874:      	mov	r10, r1
   12878:      	mov	r9, r2
   1287c:      	mov	r7, r3
   12880:      	add	r8, pc, r5
   12884:      	mov	r1, #96
   12888:      	movw	r3, #0x292
   1288c:      	mov	r0, #1
   12890:      	mov	r2, r8
   12894:      	bl	0x1eb6c <wcalloc_real>  @ imm = #0xc2d0
   12898:      	mov	r2, r8
   1289c:      	mov	r1, #12
   128a0:      	movw	r3, #0x293
   128a4:      	mov	r4, r0
   128a8:      	mov	r0, #1
   128ac:      	bl	0x1eb6c <wcalloc_real>  @ imm = #0xc2b8
   128b0:      	mov	r5, r0
   128b4:      	mov	r0, r6
   128b8:      	bl	0xc71c <wl_display_get_event_loop@plt> @ imm = #-0x61a4
   128bc:      	mov	r8, r0
   128c0:      	mov	r0, r4
   128c4:      	bl	0xc590 <wl_list_init@plt> @ imm = #-0x633c
   128c8:      	ldr	r3, [pc, #0x60]         @ 0x12930 <wlxs_config_has_any+0x1198>
   128cc:      	mov	r0, r10
   128d0:      	add	r1, pc, r3
   128d4:      	str	r1, [r4, #0x1c]
   128d8:      	bl	0xcad0 <__strdup@plt>   @ imm = #-0x5e10
   128dc:      	cmp	r7, #0
   128e0:      	str	r9, [r4, #0x8]
   128e4:      	str	r0, [r4, #0xc]
   128e8:      	beq	0x12904 <wlxs_config_has_any+0x116c> @ imm = #0x14
   128ec:      	mov	r1, r7
   128f0:      	add	r0, r4, #64
   128f4:      	mov	r2, #24
   128f8:      	bl	0xc7f4 <memcpy@plt>     @ imm = #-0x610c
   128fc:      	mov	r0, #1
   12900:      	strb	r0, [r4, #0x58]
   12904:      	ldr	r2, [pc, #0x28]         @ 0x12934 <wlxs_config_has_any+0x119c>
   12908:      	mov	r0, r8
   1290c:      	stm	r5, {r4, r6}
   12910:      	add	r1, pc, r2
   12914:      	mov	r2, r5
   12918:      	bl	0xcb30 <wl_event_loop_add_idle@plt+0xc> @ imm = #-0x5df0
   1291c:      	str	r0, [r5, #0x8]
   12920:      	mov	r0, r5
   12924:      	pop	{r4, r5, r6, r7, r8, r9, r10, lr}
   12928:      	b	0x127a0 <wlxs_config_has_any+0x1008> @ imm = #-0x190
   1292c:      	ldrdeq	lr, pc, [r0], -r12
   12930:      	<unknown>
   12934:      	<unknown>
   12938:      	mov	r2, r1
   1293c:      	ldr	r1, [pc, #0x8]          @ 0x1294c <wlxs_config_has_any+0x11b4>
   12940:      	mov	r0, #1
   12944:      	add	r1, pc, r1
   12948:      	b	0x1e8a0 <wlxs_log>      @ imm = #0xbf50
   1294c:      	andeq	lr, r0, r8, lsr #8
   12950:      	mov	r2, r1
   12954:      	ldr	r1, [pc, #0x8]          @ 0x12964 <wlxs_config_has_any+0x11cc>
   12958:      	mov	r0, #0
   1295c:      	add	r1, pc, r1
   12960:      	b	0x1e8a0 <wlxs_log>      @ imm = #0xbf38
   12964:      	andeq	lr, r0, r12, lsl r4

00012968 <wlxs_load_image>:
   12968:      	cmp	r0, #0
   1296c:      	push	{r4, r5, r6, r7, r8, r9, r10, lr}
   12970:      	mov	r5, r1
   12974:      	sub	sp, sp, #48
   12978:      	mov	r6, r2
   1297c:      	mov	r7, r3
   12980:      	beq	0x12bb0 <wlxs_load_image+0x248> @ imm = #0x228
   12984:      	cmp	r1, #0
   12988:      	beq	0x12c10 <wlxs_load_image+0x2a8> @ imm = #0x280
   1298c:      	cmp	r2, #0
   12990:      	beq	0x12bf0 <wlxs_load_image+0x288> @ imm = #0x258
   12994:      	cmp	r3, #0
   12998:      	beq	0x12bd0 <wlxs_load_image+0x268> @ imm = #0x230
   1299c:      	ldr	r1, [pc, #0x28c]        @ 0x12c30 <wlxs_load_image+0x2c8>
   129a0:      	add	r1, pc, r1
   129a4:      	bl	0xc668 <fopen@plt>      @ imm = #-0x6344
   129a8:      	subs	r8, r0, #0
   129ac:      	beq	0x12ba8 <wlxs_load_image+0x240> @ imm = #0x1f4
   129b0:      	ldr	r0, [pc, #0x27c]        @ 0x12c34 <wlxs_load_image+0x2cc>
   129b4:      	mov	r1, #0
   129b8:      	ldr	r2, [pc, #0x278]        @ 0x12c38 <wlxs_load_image+0x2d0>
   129bc:      	ldr	r3, [pc, #0x278]        @ 0x12c3c <wlxs_load_image+0x2d4>
   129c0:      	add	r0, pc, r0
   129c4:      	add	r2, pc, r2
   129c8:      	add	r3, pc, r3
   129cc:      	bl	0xc908 <png_create_read_struct@plt> @ imm = #-0x60cc
   129d0:      	cmp	r0, #0
   129d4:      	mov	r9, r0
   129d8:      	str	r0, [sp, #0x18]
   129dc:      	beq	0x12b60 <wlxs_load_image+0x1f8> @ imm = #0x17c
   129e0:      	bl	0xc56c <png_create_info_struct@plt> @ imm = #-0x647c
   129e4:      	cmp	r0, #0
   129e8:      	str	r0, [sp, #0x1c]
   129ec:      	beq	0x12b74 <wlxs_load_image+0x20c> @ imm = #0x180
   129f0:      	ldr	r0, [sp, #0x18]
   129f4:      	mov	r1, r8
   129f8:      	bl	0xc7a0 <png_init_io@plt> @ imm = #-0x6260
   129fc:      	ldr	r0, [sp, #0x18]
   12a00:      	ldr	r1, [sp, #0x1c]
   12a04:      	add	r4, sp, #44
   12a08:      	bl	0xc6f8 <png_read_info@plt> @ imm = #-0x6318
   12a0c:      	add	r10, sp, #40
   12a10:      	mov	r12, #0
   12a14:      	ldr	r1, [sp, #0x1c]
   12a18:      	add	r2, sp, #32
   12a1c:      	str	r12, [sp, #0x8]
   12a20:      	str	r12, [sp, #0xc]
   12a24:      	add	r3, sp, #36
   12a28:      	str	r12, [sp, #0x10]
   12a2c:      	ldr	r0, [sp, #0x18]
   12a30:      	str	r4, [sp]
   12a34:      	str	r10, [sp, #0x4]
   12a38:      	bl	0xc638 <png_get_IHDR@plt> @ imm = #-0x6408
   12a3c:      	ldr	r0, [sp, #0x18]
   12a40:      	bl	0xca04 <png_set_strip_16@plt> @ imm = #-0x6044
   12a44:      	ldr	r1, [sp, #0x28]
   12a48:      	cmp	r1, #3
   12a4c:      	beq	0x12b98 <wlxs_load_image+0x230> @ imm = #0x144
   12a50:      	cmp	r1, #0
   12a54:      	bne	0x12a64 <wlxs_load_image+0xfc> @ imm = #0x8
   12a58:      	ldr	lr, [sp, #0x2c]
   12a5c:      	cmp	lr, #7
   12a60:      	ble	0x12b80 <wlxs_load_image+0x218> @ imm = #0x118
   12a64:      	ldr	r0, [sp, #0x18]
   12a68:      	mov	r2, #16
   12a6c:      	ldr	r1, [sp, #0x1c]
   12a70:      	bl	0xc4e8 <png_get_valid@plt> @ imm = #-0x6590
   12a74:      	cmp	r0, #0
   12a78:      	bne	0x12b8c <wlxs_load_image+0x224> @ imm = #0x10c
   12a7c:      	mov	r2, #1
   12a80:      	mov	r1, #255
   12a84:      	ldr	r0, [sp, #0x18]
   12a88:      	bl	0xc8f0 <png_set_filler@plt> @ imm = #-0x61a0
   12a8c:      	ldr	r0, [sp, #0x18]
   12a90:      	bl	0xca4c <png_set_bgr@plt> @ imm = #-0x604c
   12a94:      	ldr	r0, [sp, #0x18]
   12a98:      	ldr	r1, [sp, #0x1c]
   12a9c:      	bl	0xc95c <png_read_update_info@plt> @ imm = #-0x6148
   12aa0:      	ldr	r1, [sp, #0x1c]
   12aa4:      	ldr	r0, [sp, #0x18]
   12aa8:      	bl	0xc764 <png_get_rowbytes@plt> @ imm = #-0x634c
   12aac:      	ldr	r9, [pc, #0x18c]        @ 0x12c40 <wlxs_load_image+0x2d8>
   12ab0:      	mov	r2, #96
   12ab4:      	add	r9, pc, r9
   12ab8:      	mov	r1, r9
   12abc:      	mov	r4, r0
   12ac0:      	ldr	r0, [sp, #0x24]
   12ac4:      	lsl	r0, r0, #2
   12ac8:      	bl	0x1eb90 <wmalloc_real>  @ imm = #0xc0c0
   12acc:      	ldr	r3, [sp, #0x24]
   12ad0:      	mov	r1, r9
   12ad4:      	mov	r2, #97
   12ad8:      	mov	r10, r0
   12adc:      	mul	r0, r3, r4
   12ae0:      	bl	0x1eb90 <wmalloc_real>  @ imm = #0xc0a8
   12ae4:      	ldr	r2, [sp, #0x24]
   12ae8:      	cmp	r2, #0
   12aec:      	addne	r2, r10, r2, lsl #2
   12af0:      	movne	r12, r10
   12af4:      	mov	r9, r0
   12af8:      	movne	lr, r0
   12afc:      	beq	0x12b10 <wlxs_load_image+0x1a8> @ imm = #0xc
   12b00:      	str	lr, [r12], #4
   12b04:      	cmp	r12, r2
   12b08:      	add	lr, lr, r4
   12b0c:      	bne	0x12b00 <wlxs_load_image+0x198> @ imm = #-0x14
   12b10:      	ldr	r0, [sp, #0x18]
   12b14:      	mov	r1, r10
   12b18:      	bl	0xc7e8 <png_read_image@plt> @ imm = #-0x6338
   12b1c:      	ldr	r1, [sp, #0x20]
   12b20:      	ldr	r3, [sp, #0x24]
   12b24:      	mov	r0, r10
   12b28:      	str	r1, [r5]
   12b2c:      	str	r3, [r6]
   12b30:      	str	r4, [r7]
   12b34:      	bl	0xc728 <free@plt>       @ imm = #-0x6414
   12b38:      	ldr	r1, [sp, #0x1c]
   12b3c:      	ldr	r0, [sp, #0x18]
   12b40:      	bl	0xc8b4 <png_read_end@plt> @ imm = #-0x6294
   12b44:      	ldr	r5, [sp, #0x1c]
   12b48:      	cmp	r5, #0
   12b4c:      	addne	r1, sp, #28
   12b50:      	beq	0x12b78 <wlxs_load_image+0x210> @ imm = #0x20
   12b54:      	add	r0, sp, #24
   12b58:      	mov	r2, #0
   12b5c:      	bl	0xca58 <png_destroy_read_struct@plt> @ imm = #-0x610c
   12b60:      	mov	r0, r8
   12b64:      	bl	0xc5e4 <fclose@plt>     @ imm = #-0x6588
   12b68:      	mov	r0, r9
   12b6c:      	add	sp, sp, #48
   12b70:      	pop	{r4, r5, r6, r7, r8, r9, r10, pc}
   12b74:      	mov	r9, r0
   12b78:      	mov	r1, #0
   12b7c:      	b	0x12b54 <wlxs_load_image+0x1ec> @ imm = #-0x30
   12b80:      	ldr	r0, [sp, #0x18]
   12b84:      	bl	0xc518 <png_set_expand_gray_1_2_4_to_8@plt> @ imm = #-0x6674
   12b88:      	b	0x12a64 <wlxs_load_image+0xfc> @ imm = #-0x12c
   12b8c:      	ldr	r0, [sp, #0x18]
   12b90:      	bl	0xc68c <png_set_tRNS_to_alpha@plt> @ imm = #-0x650c
   12b94:      	b	0x12a7c <wlxs_load_image+0x114> @ imm = #-0x120
   12b98:      	ldr	r0, [sp, #0x18]
   12b9c:      	bl	0xc7ac <png_set_palette_to_rgb@plt> @ imm = #-0x63f8
   12ba0:      	ldr	r1, [sp, #0x28]
   12ba4:      	b	0x12a50 <wlxs_load_image+0xe8> @ imm = #-0x15c
   12ba8:      	mov	r9, r8
   12bac:      	b	0x12b68 <wlxs_load_image+0x200> @ imm = #-0x4c
   12bb0:      	ldr	r2, [pc, #0x8c]         @ 0x12c44 <wlxs_load_image+0x2dc>
   12bb4:      	ldr	r1, [pc, #0x8c]         @ 0x12c48 <wlxs_load_image+0x2e0>
   12bb8:      	ldr	r3, [pc, #0x8c]         @ 0x12c4c <wlxs_load_image+0x2e4>
   12bbc:      	add	r0, pc, r2
   12bc0:      	add	r1, pc, r1
   12bc4:      	mov	r2, #51
   12bc8:      	add	r3, pc, r3
   12bcc:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x650c
   12bd0:      	ldr	r6, [pc, #0x78]         @ 0x12c50 <wlxs_load_image+0x2e8>
   12bd4:      	mov	r2, #54
   12bd8:      	ldr	r7, [pc, #0x74]         @ 0x12c54 <wlxs_load_image+0x2ec>
   12bdc:      	ldr	r8, [pc, #0x74]         @ 0x12c58 <wlxs_load_image+0x2f0>
   12be0:      	add	r0, pc, r6
   12be4:      	add	r1, pc, r7
   12be8:      	add	r3, pc, r8
   12bec:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x652c
   12bf0:      	ldr	lr, [pc, #0x64]         @ 0x12c5c <wlxs_load_image+0x2f4>
   12bf4:      	mov	r2, #53
   12bf8:      	ldr	r9, [pc, #0x60]         @ 0x12c60 <wlxs_load_image+0x2f8>
   12bfc:      	ldr	r4, [pc, #0x60]         @ 0x12c64 <wlxs_load_image+0x2fc>
   12c00:      	add	r0, pc, lr
   12c04:      	add	r1, pc, r9
   12c08:      	add	r3, pc, r4
   12c0c:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x654c
   12c10:      	ldr	r0, [pc, #0x50]         @ 0x12c68 <wlxs_load_image+0x300>
   12c14:      	mov	r2, #52
   12c18:      	ldr	r10, [pc, #0x4c]        @ 0x12c6c <wlxs_load_image+0x304>
   12c1c:      	ldr	r12, [pc, #0x4c]        @ 0x12c70 <wlxs_load_image+0x308>
   12c20:      	add	r0, pc, r0
   12c24:      	add	r1, pc, r10
   12c28:      	add	r3, pc, r12
   12c2c:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x656c
   12c30:      	andeq	lr, r0, r4, lsr #8
   12c34:      	andeq	lr, r0, r8, lsl #8
   12c38:      	<unknown>
   12c3c:      	<unknown>
   12c40:      	ldrdeq	lr, pc, [r0], -r12
   12c44:      	andeq	lr, r0, r8, asr #3
   12c48:      	ldrdeq	lr, pc, [r0], -r0
   12c4c:      	muleq	r0, r4, r1
   12c50:      	ldrdeq	lr, pc, [r0], -r8
   12c54:      	andeq	lr, r0, r12, lsr #3
   12c58:      	andeq	lr, r0, r4, ror r1
   12c5c:      	andeq	lr, r0, r12, lsr #3
   12c60:      	andeq	lr, r0, r12, lsl #3
   12c64:      	andeq	lr, r0, r4, asr r1
   12c68:      	andeq	lr, r0, r0, lsl #3
   12c6c:      	andeq	lr, r0, r12, ror #2
   12c70:      	andeq	lr, r0, r4, lsr r1
   12c74:      	add	r0, r0, #16
   12c78:      	b	0xc6d4 <wl_list_remove@plt> @ imm = #-0x65ac
   12c7c:      	push	{r4, lr}
   12c80:      	subs	r4, r0, #0
   12c84:      	beq	0x12ca0 <wlxs_load_image+0x338> @ imm = #0x14
   12c88:      	bl	0xc6d4 <wl_list_remove@plt> @ imm = #-0x65bc
   12c8c:      	mov	r0, r4
   12c90:      	bl	0xc590 <wl_list_init@plt> @ imm = #-0x6708
   12c94:      	mov	r3, #0
   12c98:      	str	r3, [r4, #0x10]
   12c9c:      	pop	{r4, pc}
   12ca0:      	ldr	r0, [pc, #0x10]         @ 0x12cb8 <wlxs_load_image+0x350>
   12ca4:      	mov	r2, #66
   12ca8:      	ldr	r1, [pc, #0xc]          @ 0x12cbc <wlxs_load_image+0x354>
   12cac:      	add	r0, pc, r0
   12cb0:      	add	r1, pc, r1
   12cb4:      	bl	0x1ea54 <npe_abort>     @ imm = #0xbd98
   12cb8:      	andeq	r12, r0, r8, lsl #25
   12cbc:      	strheq	lr, [r0], -r8
   12cc0:      	push	{r4, lr}
   12cc4:      	subs	r4, r0, #0
   12cc8:      	beq	0x12ce4 <wlxs_load_image+0x37c> @ imm = #0x14
   12ccc:      	bl	0xc6d4 <wl_list_remove@plt> @ imm = #-0x6600
   12cd0:      	mov	r0, r4
   12cd4:      	bl	0xc590 <wl_list_init@plt> @ imm = #-0x674c
   12cd8:      	mov	r3, #0
   12cdc:      	str	r3, [r4, #0x18]
   12ce0:      	pop	{r4, pc}
   12ce4:      	ldr	r0, [pc, #0x10]         @ 0x12cfc <wlxs_load_image+0x394>
   12ce8:      	mov	r2, #56
   12cec:      	ldr	r1, [pc, #0xc]          @ 0x12d00 <wlxs_load_image+0x398>
   12cf0:      	add	r0, pc, r0
   12cf4:      	add	r1, pc, r1
   12cf8:      	bl	0x1ea54 <npe_abort>     @ imm = #0xbd54
   12cfc:      	andeq	r12, r0, r4, asr #24
   12d00:      	andeq	lr, r0, r4, ror r2
   12d04:      	push	{r4, lr}
   12d08:      	subs	r4, r0, #0
   12d0c:      	beq	0x12d28 <wlxs_load_image+0x3c0> @ imm = #0x14
   12d10:      	bl	0xc6d4 <wl_list_remove@plt> @ imm = #-0x6644
   12d14:      	mov	r0, r4
   12d18:      	bl	0xc590 <wl_list_init@plt> @ imm = #-0x6790
   12d1c:      	mov	r3, #0
   12d20:      	str	r3, [r4, #-0x4]
   12d24:      	pop	{r4, pc}
   12d28:      	ldr	r0, [pc, #0x10]         @ 0x12d40 <wlxs_load_image+0x3d8>
   12d2c:      	mov	r2, #119
   12d30:      	ldr	r1, [pc, #0xc]          @ 0x12d44 <wlxs_load_image+0x3dc>
   12d34:      	add	r0, pc, r0
   12d38:      	add	r1, pc, r1
   12d3c:      	bl	0x1ea54 <npe_abort>     @ imm = #0xbd10
   12d40:      	andeq	r12, r0, r0, lsl #24
   12d44:      	andeq	lr, r0, r0, lsr r2
   12d48:      	push	{r3, lr}
   12d4c:      	ldr	r3, [r0, #0x34]
   12d50:      	cmp	r3, #0
   12d54:      	addne	r1, r0, #48
   12d58:      	movne	r0, #0
   12d5c:      	bne	0x12d78 <wlxs_load_image+0x410> @ imm = #0x14
   12d60:      	b	0x12d9c <wlxs_load_image+0x434> @ imm = #0x34
   12d64:      	ldr	r2, [r3, #0x18]
   12d68:      	ldr	r3, [r3, #0x4]
   12d6c:      	orr	r0, r0, r2
   12d70:      	cmp	r3, #0
   12d74:      	beq	0x12d84 <wlxs_load_image+0x41c> @ imm = #0x8
   12d78:      	cmp	r3, r1
   12d7c:      	bne	0x12d64 <wlxs_load_image+0x3fc> @ imm = #-0x20
   12d80:      	pop	{r3, pc}
   12d84:      	ldr	r0, [pc, #0x28]         @ 0x12db4 <wlxs_load_image+0x44c>
   12d88:      	movw	r2, #0x1a3
   12d8c:      	ldr	r1, [pc, #0x24]         @ 0x12db8 <wlxs_load_image+0x450>
   12d90:      	add	r0, pc, r0
   12d94:      	add	r1, pc, r1
   12d98:      	bl	0x1ea54 <npe_abort>     @ imm = #0xbcb4
   12d9c:      	ldr	r12, [pc, #0x18]        @ 0x12dbc <wlxs_load_image+0x454>
   12da0:      	movw	r2, #0x1a3
   12da4:      	ldr	lr, [pc, #0x14]         @ 0x12dc0 <wlxs_load_image+0x458>
   12da8:      	add	r0, pc, r12
   12dac:      	add	r1, pc, lr
   12db0:      	bl	0x1ea54 <npe_abort>     @ imm = #0xbc9c
   12db4:      	andeq	lr, r0, r0, lsl #4
   12db8:      	ldrdeq	lr, pc, [r0], -r4
   12dbc:      	ldrdeq	lr, pc, [r0], -r0
   12dc0:      	strheq	lr, [r0], -r12
   12dc4:      	cmp	r1, #0
   12dc8:      	push	{r5, r6, r7, lr}
   12dcc:      	mov	r7, r0
   12dd0:      	mov	r6, r2
   12dd4:      	beq	0x12e10 <wlxs_load_image+0x4a8> @ imm = #0x34
   12dd8:      	ldr	r12, [r1, #0x24]
   12ddc:      	cmp	r12, #0
   12de0:      	beq	0x12e30 <wlxs_load_image+0x4c8> @ imm = #0x48
   12de4:      	ldr	r5, [r12, #0x10]
   12de8:      	cmp	r5, #0
   12dec:      	popeq	{r5, r6, r7, pc}
   12df0:      	mov	r0, r1
   12df4:      	bl	0xc8d8 <wl_resource_get_version@plt> @ imm = #-0x6524
   12df8:      	mov	r1, r7
   12dfc:      	mov	r3, r6
   12e00:      	mov	r2, r0
   12e04:      	mov	r0, r5
   12e08:      	pop	{r5, r6, r7, lr}
   12e0c:      	b	0x167ec <wlxs_input_group_notify_key+0x6bc> @ imm = #0x39d8
   12e10:      	ldr	r2, [pc, #0x38]         @ 0x12e50 <wlxs_load_image+0x4e8>
   12e14:      	ldr	r5, [pc, #0x38]         @ 0x12e54 <wlxs_load_image+0x4ec>
   12e18:      	ldr	r6, [pc, #0x38]         @ 0x12e58 <wlxs_load_image+0x4f0>
   12e1c:      	add	r0, pc, r2
   12e20:      	add	r1, pc, r5
   12e24:      	movw	r2, #0x21a
   12e28:      	add	r3, pc, r6
   12e2c:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x676c
   12e30:      	ldr	r0, [pc, #0x24]         @ 0x12e5c <wlxs_load_image+0x4f4>
   12e34:      	mov	r2, #540
   12e38:      	ldr	r1, [pc, #0x20]         @ 0x12e60 <wlxs_load_image+0x4f8>
   12e3c:      	ldr	r3, [pc, #0x20]         @ 0x12e64 <wlxs_load_image+0x4fc>
   12e40:      	add	r0, pc, r0
   12e44:      	add	r1, pc, r1
   12e48:      	add	r3, pc, r3
   12e4c:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x678c
   12e50:      	andeq	pc, r0, r12, lsl r5
   12e54:      	andeq	lr, r0, r8, asr #2
   12e58:      	andeq	sp, r0, r8, lsr #31
   12e5c:      	andeq	sp, r0, r8, ror #8
   12e60:      	andeq	lr, r0, r4, lsr #2
   12e64:      	andeq	sp, r0, r8, lsl #31
   12e68:      	cmp	r1, #0
   12e6c:      	push	{r5, r6, r7, lr}
   12e70:      	mov	r7, r0
   12e74:      	mov	r6, r2
   12e78:      	beq	0x12eb4 <wlxs_load_image+0x54c> @ imm = #0x34
   12e7c:      	ldr	r12, [r1, #0x24]
   12e80:      	cmp	r12, #0
   12e84:      	beq	0x12ed8 <wlxs_load_image+0x570> @ imm = #0x4c
   12e88:      	ldr	r5, [r12, #0xc]
   12e8c:      	cmp	r5, #0
   12e90:      	popeq	{r5, r6, r7, pc}
   12e94:      	mov	r0, r1
   12e98:      	bl	0xc8d8 <wl_resource_get_version@plt> @ imm = #-0x65c8
   12e9c:      	mov	r1, r7
   12ea0:      	mov	r3, r6
   12ea4:      	mov	r2, r0
   12ea8:      	mov	r0, r5
   12eac:      	pop	{r5, r6, r7, lr}
   12eb0:      	b	0x15f10 <wlxs_input_group_notify_axis+0x27c> @ imm = #0x3058
   12eb4:      	ldr	r2, [pc, #0x40]         @ 0x12efc <wlxs_load_image+0x594>
   12eb8:      	ldr	r7, [pc, #0x40]         @ 0x12f00 <wlxs_load_image+0x598>
   12ebc:      	ldr	lr, [pc, #0x40]         @ 0x12f04 <wlxs_load_image+0x59c>
   12ec0:      	add	r6, pc, r2
   12ec4:      	add	r0, pc, r7
   12ec8:      	mov	r2, #524
   12ecc:      	add	r3, r6, #24
   12ed0:      	add	r1, pc, lr
   12ed4:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x6814
   12ed8:      	ldr	r3, [pc, #0x28]         @ 0x12f08 <wlxs_load_image+0x5a0>
   12edc:      	movw	r2, #0x20e
   12ee0:      	ldr	r0, [pc, #0x24]         @ 0x12f0c <wlxs_load_image+0x5a4>
   12ee4:      	ldr	r5, [pc, #0x24]         @ 0x12f10 <wlxs_load_image+0x5a8>
   12ee8:      	add	r1, pc, r3
   12eec:      	add	r3, r1, #24
   12ef0:      	add	r0, pc, r0
   12ef4:      	add	r1, pc, r5
   12ef8:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x6838
   12efc:      	andeq	sp, r0, r0, lsl pc
   12f00:      	andeq	pc, r0, r4, ror r4
   12f04:      	muleq	r0, r8, r0
   12f08:      	andeq	sp, r0, r8, ror #29
   12f0c:      	strheq	sp, [r0], -r8
   12f10:      	andeq	lr, r0, r4, ror r0
   12f14:      	cmp	r1, #0
   12f18:      	push	{r5, r6, r7, lr}
   12f1c:      	mov	r7, r0
   12f20:      	mov	r6, r2
   12f24:      	beq	0x12f60 <wlxs_load_image+0x5f8> @ imm = #0x34
   12f28:      	ldr	r12, [r1, #0x24]
   12f2c:      	cmp	r12, #0
   12f30:      	beq	0x12f84 <wlxs_load_image+0x61c> @ imm = #0x4c
   12f34:      	ldr	r5, [r12, #0x8]
   12f38:      	cmp	r5, #0
   12f3c:      	popeq	{r5, r6, r7, pc}
   12f40:      	mov	r0, r1
   12f44:      	bl	0xc8d8 <wl_resource_get_version@plt> @ imm = #-0x6674
   12f48:      	mov	r1, r7
   12f4c:      	mov	r3, r6
   12f50:      	mov	r2, r0
   12f54:      	mov	r0, r5
   12f58:      	pop	{r5, r6, r7, lr}
   12f5c:      	b	0x158ec <wlxs_output_repaint+0x3e4> @ imm = #0x2988
   12f60:      	ldr	r2, [pc, #0x40]         @ 0x12fa8 <wlxs_load_image+0x640>
   12f64:      	ldr	r7, [pc, #0x40]         @ 0x12fac <wlxs_load_image+0x644>
   12f68:      	ldr	lr, [pc, #0x40]         @ 0x12fb0 <wlxs_load_image+0x648>
   12f6c:      	add	r6, pc, r2
   12f70:      	add	r0, pc, r7
   12f74:      	movw	r2, #0x1fe
   12f78:      	add	r3, r6, #52
   12f7c:      	add	r1, pc, lr
   12f80:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x68c0
   12f84:      	ldr	r3, [pc, #0x28]         @ 0x12fb4 <wlxs_load_image+0x64c>
   12f88:      	mov	r2, #512
   12f8c:      	ldr	r0, [pc, #0x24]         @ 0x12fb8 <wlxs_load_image+0x650>
   12f90:      	ldr	r5, [pc, #0x24]         @ 0x12fbc <wlxs_load_image+0x654>
   12f94:      	add	r1, pc, r3
   12f98:      	add	r3, r1, #52
   12f9c:      	add	r0, pc, r0
   12fa0:      	add	r1, pc, r5
   12fa4:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x68e4
   12fa8:      	andeq	sp, r0, r4, ror #28
   12fac:      	andeq	pc, r0, r8, asr #7
   12fb0:      	andeq	sp, r0, r12, ror #31
   12fb4:      	andeq	sp, r0, r12, lsr lr
   12fb8:      	andeq	sp, r0, r12, lsl #6
   12fbc:      	andeq	sp, r0, r8, asr #31
   12fc0:      	push	{r3, r4, r5, lr}
   12fc4:      	mov	r4, r0
   12fc8:      	mov	r5, r1
   12fcc:      	bl	0xc590 <wl_list_init@plt> @ imm = #-0x6a44
   12fd0:      	add	r0, r4, #12
   12fd4:      	bl	0xc590 <wl_list_init@plt> @ imm = #-0x6a4c
   12fd8:      	ldr	r1, [pc, #0x24]         @ 0x13004 <wlxs_load_image+0x69c>
   12fdc:      	ldr	r2, [pc, #0x24]         @ 0x13008 <wlxs_load_image+0x6a0>
   12fe0:      	mov	r3, #0
   12fe4:      	add	r0, pc, r1
   12fe8:      	str	r5, [r4, #0x20]
   12fec:      	add	r12, pc, r2
   12ff0:      	str	r0, [r4, #0x8]
   12ff4:      	str	r12, [r4, #0x14]
   12ff8:      	str	r3, [r4, #0x18]
   12ffc:      	str	r3, [r4, #0x1c]
   13000:      	pop	{r3, r4, r5, pc}
   13004:      	<unknown>
   13008:      	<unknown>
   1300c:      	push	{r4, lr}
   13010:      	mov	r4, r0
   13014:      	bl	0xc6d4 <wl_list_remove@plt> @ imm = #-0x6948
   13018:      	add	r0, r4, #12
   1301c:      	pop	{r4, lr}
   13020:      	b	0xc6d4 <wl_list_remove@plt> @ imm = #-0x6954
   13024:      	push	{r3, r4, r5, r6, r7, lr}
   13028:      	add	r6, r0, #12
   1302c:      	mov	r5, r1
   13030:      	mov	r4, r0
   13034:      	bl	0xc6d4 <wl_list_remove@plt> @ imm = #-0x6968
   13038:      	mov	r0, r6
   1303c:      	bl	0xc6d4 <wl_list_remove@plt> @ imm = #-0x6970
   13040:      	mov	r0, r4
   13044:      	bl	0xc590 <wl_list_init@plt> @ imm = #-0x6abc
   13048:      	mov	r0, r6
   1304c:      	bl	0xc590 <wl_list_init@plt> @ imm = #-0x6ac4
   13050:      	cmp	r5, #0
   13054:      	moveq	r7, r5
   13058:      	beq	0x13094 <wlxs_load_image+0x72c> @ imm = #0x34
   1305c:      	mov	r0, r5
   13060:      	bl	0xc4d0 <wl_resource_get_client@plt> @ imm = #-0x6b98
   13064:      	mov	r1, r0
   13068:      	ldr	r0, [r4, #0x20]
   1306c:      	bl	0xc5b4 <wl_resource_find_for_client@plt> @ imm = #-0x6ac0
   13070:      	mov	r1, r4
   13074:      	mov	r7, r0
   13078:      	mov	r0, r5
   1307c:      	bl	0xc800 <wl_resource_add_destroy_listener@plt> @ imm = #-0x6884
   13080:      	cmp	r7, #0
   13084:      	beq	0x13094 <wlxs_load_image+0x72c> @ imm = #0x8
   13088:      	mov	r1, r6
   1308c:      	mov	r0, r7
   13090:      	bl	0xc800 <wl_resource_add_destroy_listener@plt> @ imm = #-0x6898
   13094:      	str	r5, [r4, #0x18]
   13098:      	str	r7, [r4, #0x1c]
   1309c:      	pop	{r3, r4, r5, r6, r7, pc}
   130a0:      	push	{r3, r4, r5, lr}
   130a4:      	mov	r2, #88
   130a8:      	mov	r5, r1
   130ac:      	mov	r1, #0
   130b0:      	mov	r4, r0
   130b4:      	bl	0xc680 <memset@plt>     @ imm = #-0x6a3c
   130b8:      	ldr	r3, [pc, #0x1c]         @ 0x130dc <wlxs_load_image+0x774>
   130bc:      	add	r0, r4, #56
   130c0:      	add	r1, pc, r3
   130c4:      	str	r1, [r4, #0x40]
   130c8:      	bl	0xc590 <wl_list_init@plt> @ imm = #-0x6b40
   130cc:      	add	r0, r4, #12
   130d0:      	mov	r1, r5
   130d4:      	pop	{r3, r4, r5, lr}
   130d8:      	b	0x12fc0 <wlxs_load_image+0x658> @ imm = #-0x120
   130dc:      	<unknown>
   130e0:      	push	{r4, lr}
   130e4:      	mov	r4, r0
   130e8:      	add	r0, r0, #56
   130ec:      	bl	0xc6d4 <wl_list_remove@plt> @ imm = #-0x6a20
   130f0:      	ldr	r3, [r4, #0x50]
   130f4:      	cmp	r3, #0
   130f8:      	beq	0x13108 <wlxs_load_image+0x7a0> @ imm = #0x8
   130fc:      	ldr	r1, [r3, #0x8]
   13100:      	mov	r0, r4
   13104:      	blx	r1
   13108:      	add	r0, r4, #12
   1310c:      	bl	0xc6d4 <wl_list_remove@plt> @ imm = #-0x6a40
   13110:      	add	r0, r4, #24
   13114:      	pop	{r4, lr}
   13118:      	b	0xc6d4 <wl_list_remove@plt> @ imm = #-0x6a4c
   1311c:      	ldr	r3, [r0, #0x50]
   13120:      	push	{r4, r5, r6, lr}
   13124:      	cmp	r3, #0
   13128:      	mov	r4, r0
   1312c:      	mov	r5, r1
   13130:      	mov	r6, r2
   13134:      	beq	0x13174 <wlxs_load_image+0x80c> @ imm = #0x38
   13138:      	ldr	r1, [r3, #0x8]
   1313c:      	blx	r1
   13140:      	cmp	r5, #0
   13144:      	strne	r5, [r4, #0x50]
   13148:      	strne	r6, [r4, #0x54]
   1314c:      	popne	{r4, r5, r6, pc}
   13150:      	ldr	r0, [pc, #0x40]         @ 0x13198 <wlxs_load_image+0x830>
   13154:      	mov	r2, #152
   13158:      	ldr	r5, [pc, #0x3c]         @ 0x1319c <wlxs_load_image+0x834>
   1315c:      	ldr	r6, [pc, #0x3c]         @ 0x131a0 <wlxs_load_image+0x838>
   13160:      	add	r4, pc, r0
   13164:      	add	r3, r4, #76
   13168:      	add	r0, pc, r5
   1316c:      	add	r1, pc, r6
   13170:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x6ab0
   13174:      	ldr	r2, [pc, #0x28]         @ 0x131a4 <wlxs_load_image+0x83c>
   13178:      	ldr	lr, [pc, #0x28]         @ 0x131a8 <wlxs_load_image+0x840>
   1317c:      	ldr	r1, [pc, #0x28]         @ 0x131ac <wlxs_load_image+0x844>
   13180:      	add	r12, pc, r2
   13184:      	add	r0, pc, lr
   13188:      	mov	r2, #150
   1318c:      	add	r3, r12, #76
   13190:      	add	r1, pc, r1
   13194:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x6ad4
   13198:      	andeq	sp, r0, r0, ror r12
   1319c:      	andeq	sp, r0, r12, asr #28
   131a0:      	strdeq	sp, lr, [r0], -r12
   131a4:      	andeq	sp, r0, r0, asr r12
   131a8:      	andeq	sp, r0, r0, lsr #28
   131ac:      	ldrdeq	sp, lr, [r0], -r8
   131b0:      	push	{r4, r5, r6, lr}
   131b4:      	mov	r4, r0
   131b8:      	ldr	r0, [r0, #0x24]
   131bc:      	sub	sp, sp, #8
   131c0:      	mov	r6, r1
   131c4:      	mov	r5, r2
   131c8:      	cmp	r0, #0
   131cc:      	beq	0x13208 <wlxs_load_image+0x8a0> @ imm = #0x34
   131d0:      	bl	0xc674 <wl_resource_get_user_data@plt> @ imm = #-0x6b64
   131d4:      	cmp	r0, #0
   131d8:      	beq	0x13248 <wlxs_load_image+0x8e0> @ imm = #0x68
   131dc:      	ldr	r1, [r4, #0x34]
   131e0:      	mov	r3, #0
   131e4:      	str	r3, [sp]
   131e8:      	cmp	r1, r3
   131ec:      	str	r3, [sp, #0x4]
   131f0:      	beq	0x13208 <wlxs_load_image+0x8a0> @ imm = #0x10
   131f4:      	mov	r2, sp
   131f8:      	add	r3, sp, #4
   131fc:      	bl	0x1bac0 <wlxs_surface_post_frame+0xe8> @ imm = #0x88bc
   13200:      	cmp	r0, #0
   13204:      	bne	0x13210 <wlxs_load_image+0x8a8> @ imm = #0x4
   13208:      	add	sp, sp, #8
   1320c:      	pop	{r4, r5, r6, pc}
   13210:      	mov	r1, r6
   13214:      	mov	r2, r5
   13218:      	ldr	r0, [r4, #0x34]
   1321c:      	bl	0x1c8fc <wlxs_view_transform_to_local> @ imm = #0x96d8
   13220:      	ldr	r1, [r6]
   13224:      	ldr	r2, [sp]
   13228:      	ldr	r0, [sp, #0x4]
   1322c:      	sub	r12, r1, r2, lsl #8
   13230:      	str	r12, [r6]
   13234:      	ldr	r4, [r5]
   13238:      	sub	r6, r4, r0, lsl #8
   1323c:      	str	r6, [r5]
   13240:      	add	sp, sp, #8
   13244:      	pop	{r4, r5, r6, pc}
   13248:      	ldr	lr, [pc, #0x1c]         @ 0x1326c <wlxs_load_image+0x904>
   1324c:      	mov	r2, #162
   13250:      	ldr	r3, [pc, #0x18]         @ 0x13270 <wlxs_load_image+0x908>
   13254:      	ldr	r1, [pc, #0x18]         @ 0x13274 <wlxs_load_image+0x90c>
   13258:      	add	r5, pc, lr
   1325c:      	add	r0, pc, r3
   13260:      	add	r3, r5, #92
   13264:      	add	r1, pc, r1
   13268:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x6ba8
   1326c:      	andeq	sp, r0, r8, ror r11
   13270:      	andeq	sp, r0, r0, ror #26
   13274:      	andeq	sp, r0, r4, lsl #26
   13278:      	push	{r4, r5, r6, lr}
   1327c:      	mov	r4, r0
   13280:      	ldr	r0, [r0, #0x24]
   13284:      	sub	sp, sp, #8
   13288:      	mov	r6, r1
   1328c:      	mov	r5, r2
   13290:      	cmp	r0, #0
   13294:      	beq	0x132d0 <wlxs_load_image+0x968> @ imm = #0x34
   13298:      	bl	0xc674 <wl_resource_get_user_data@plt> @ imm = #-0x6c2c
   1329c:      	cmp	r0, #0
   132a0:      	beq	0x13310 <wlxs_load_image+0x9a8> @ imm = #0x68
   132a4:      	ldr	r1, [r4, #0x34]
   132a8:      	mov	r3, #0
   132ac:      	str	r3, [sp]
   132b0:      	cmp	r1, r3
   132b4:      	str	r3, [sp, #0x4]
   132b8:      	beq	0x132d0 <wlxs_load_image+0x968> @ imm = #0x10
   132bc:      	mov	r2, sp
   132c0:      	add	r3, sp, #4
   132c4:      	bl	0x1bac0 <wlxs_surface_post_frame+0xe8> @ imm = #0x87f4
   132c8:      	cmp	r0, #0
   132cc:      	bne	0x132d8 <wlxs_load_image+0x970> @ imm = #0x4
   132d0:      	add	sp, sp, #8
   132d4:      	pop	{r4, r5, r6, pc}
   132d8:      	ldr	r0, [sp]
   132dc:      	mov	r1, r6
   132e0:      	ldr	lr, [r6]
   132e4:      	mov	r2, r5
   132e8:      	ldr	r12, [sp, #0x4]
   132ec:      	add	r3, lr, r0, lsl #8
   132f0:      	str	r3, [r6]
   132f4:      	ldr	r6, [r5]
   132f8:      	ldr	r0, [r4, #0x34]
   132fc:      	add	r4, r6, r12, lsl #8
   13300:      	str	r4, [r5]
   13304:      	bl	0x1c9f4 <wlxs_view_transform_to_global> @ imm = #0x96e8
   13308:      	add	sp, sp, #8
   1330c:      	pop	{r4, r5, r6, pc}
   13310:      	ldr	r1, [pc, #0x1c]         @ 0x13334 <wlxs_load_image+0x9cc>
   13314:      	mov	r2, #179
   13318:      	ldr	r0, [pc, #0x18]         @ 0x13338 <wlxs_load_image+0x9d0>
   1331c:      	ldr	lr, [pc, #0x18]         @ 0x1333c <wlxs_load_image+0x9d4>
   13320:      	add	r5, pc, r1
   13324:      	add	r0, pc, r0
   13328:      	add	r3, r5, #124
   1332c:      	add	r1, pc, lr
   13330:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x6c70
   13334:      	strheq	sp, [r0], -r0
   13338:      	muleq	r0, r8, r12
   1333c:      	andeq	sp, r0, r12, lsr r12
   13340:      	push	{r4, r5, r6, lr}
   13344:      	add	r4, r0, #56
   13348:      	mov	r6, r0
   1334c:      	mov	r5, r1
   13350:      	mov	r0, r4
   13354:      	bl	0xc6d4 <wl_list_remove@plt> @ imm = #-0x6c88
   13358:      	mov	r0, r4
   1335c:      	bl	0xc590 <wl_list_init@plt> @ imm = #-0x6dd4
   13360:      	cmp	r5, #0
   13364:      	beq	0x13374 <wlxs_load_image+0xa0c> @ imm = #0x8
   13368:      	mov	r1, r4
   1336c:      	ldr	r0, [r5, #0x14]
   13370:      	bl	0xc86c <wl_list_insert@plt> @ imm = #-0x6b0c
   13374:      	str	r5, [r6, #0x34]
   13378:      	pop	{r4, r5, r6, pc}
   1337c:      	push	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
   13380:      	subs	r7, r1, #0
   13384:      	sub	sp, sp, #20
   13388:      	mov	r4, r0
   1338c:      	mov	r11, r2
   13390:      	mov	r6, r3
   13394:      	ldr	r5, [sp, #0x38]
   13398:      	ldrb	r10, [sp, #0x3c]
   1339c:      	beq	0x134a0 <wlxs_load_image+0xb38> @ imm = #0xfc
   133a0:      	add	r9, sp, #4
   133a4:      	add	r8, sp, #8
   133a8:      	add	r3, sp, #12
   133ac:      	mov	r0, r7
   133b0:      	mov	r1, r9
   133b4:      	mov	r2, r8
   133b8:      	mov	r12, #0
   133bc:      	str	r6, [sp, #0x4]
   133c0:      	str	r5, [sp, #0x8]
   133c4:      	str	r12, [sp, #0xc]
   133c8:      	bl	0x104bc <wlxs_pick_surface> @ imm = #-0x2f14
   133cc:      	ldr	r3, [r4, #0x50]
   133d0:      	cmp	r0, #0
   133d4:      	ldrne	r1, [r0]
   133d8:      	moveq	r1, r0
   133dc:      	cmp	r3, #0
   133e0:      	stmib	r4, {r5, r11}
   133e4:      	str	r6, [r4]
   133e8:      	ldr	r11, [r4, #0x24]
   133ec:      	beq	0x134c4 <wlxs_load_image+0xb5c> @ imm = #0xd0
   133f0:      	cmp	r1, r11
   133f4:      	beq	0x13438 <wlxs_load_image+0xad0> @ imm = #0x3c
   133f8:      	ldr	r12, [r3]
   133fc:      	mov	r0, r4
   13400:      	ldmib	sp, {r2, r3}
   13404:      	blx	r12
   13408:      	cmp	r0, #0
   1340c:      	beq	0x13448 <wlxs_load_image+0xae0> @ imm = #0x34
   13410:      	mov	r0, r4
   13414:      	ldr	r1, [sp, #0xc]
   13418:      	bl	0x13340 <wlxs_load_image+0x9d8> @ imm = #-0xe0
   1341c:      	ldmib	sp, {r2, r3}
   13420:      	ldr	r0, [r7]
   13424:      	str	r2, [r4, #0x44]
   13428:      	str	r3, [r4, #0x48]
   1342c:      	bl	0xc560 <wl_display_get_serial@plt> @ imm = #-0x6ed4
   13430:      	str	r0, [r4, #0x4c]
   13434:      	b	0x13470 <wlxs_load_image+0xb08> @ imm = #0x34
   13438:      	ldr	r0, [r4, #0x34]
   1343c:      	ldr	r2, [sp, #0xc]
   13440:      	cmp	r0, r2
   13444:      	bne	0x133f8 <wlxs_load_image+0xa90> @ imm = #-0x54
   13448:      	cmp	r11, #0
   1344c:      	beq	0x13468 <wlxs_load_image+0xb00> @ imm = #0x14
   13450:      	mov	r1, r9
   13454:      	mov	r2, r8
   13458:      	mov	r0, r4
   1345c:      	str	r6, [sp, #0x4]
   13460:      	str	r5, [sp, #0x8]
   13464:      	bl	0x131b0 <wlxs_load_image+0x848> @ imm = #-0x2bc
   13468:      	cmp	r10, #0
   1346c:      	bne	0x13410 <wlxs_load_image+0xaa8> @ imm = #-0x64
   13470:      	ldr	r5, [r4, #0x50]
   13474:      	mov	r0, r4
   13478:      	ldmib	sp, {r1, r2}
   1347c:      	ldr	r7, [r5, #0x4]
   13480:      	blx	r7
   13484:      	ldr	r0, [r4, #0x30]
   13488:      	cmp	r0, #0
   1348c:      	beq	0x13498 <wlxs_load_image+0xb30> @ imm = #0x4
   13490:      	ldm	r4, {r1, r2}
   13494:      	bl	0x16fec <wlxs_input_group_notify_touch_frame+0x3e0> @ imm = #0x3b50
   13498:      	add	sp, sp, #20
   1349c:      	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}
   134a0:      	ldr	r10, [pc, #0x40]        @ 0x134e8 <wlxs_load_image+0xb80>
   134a4:      	mov	r2, #206
   134a8:      	ldr	r8, [pc, #0x3c]         @ 0x134ec <wlxs_load_image+0xb84>
   134ac:      	ldr	r11, [pc, #0x3c]        @ 0x134f0 <wlxs_load_image+0xb88>
   134b0:      	add	r9, pc, r10
   134b4:      	add	r0, pc, r8
   134b8:      	add	r3, r9, #156
   134bc:      	add	r1, pc, r11
   134c0:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x6e00
   134c4:      	ldr	r1, [pc, #0x28]         @ 0x134f4 <wlxs_load_image+0xb8c>
   134c8:      	mov	r2, #217
   134cc:      	ldr	r4, [pc, #0x24]         @ 0x134f8 <wlxs_load_image+0xb90>
   134d0:      	ldr	r6, [pc, #0x24]         @ 0x134fc <wlxs_load_image+0xb94>
   134d4:      	add	lr, pc, r1
   134d8:      	add	r0, pc, r4
   134dc:      	add	r3, lr, #156
   134e0:      	add	r1, pc, r6
   134e4:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x6e24
   134e8:      	andeq	sp, r0, r0, lsr #18
   134ec:      	andeq	pc, r0, r8, ror #10
   134f0:      	andeq	sp, r0, r12, lsr #21
   134f4:      	strdeq	sp, lr, [r0], -r12
   134f8:      	andeq	sp, r0, r12, asr #21
   134fc:      	andeq	sp, r0, r8, lsl #21
   13500:      	push	{r3, r4, r5, lr}
   13504:      	mov	r4, r0
   13508:      	ldr	r0, [r0, #0x8]
   1350c:      	mov	r5, r1
   13510:      	cmp	r0, #0
   13514:      	beq	0x13524 <wlxs_load_image+0xbbc> @ imm = #0x8
   13518:      	bl	0x159e0 <wlxs_output_repaint+0x4d8> @ imm = #0x24c0
   1351c:      	cmp	r0, #0
   13520:      	popne	{r3, r4, r5, pc}
   13524:      	ldr	r0, [r4, #0x10]
   13528:      	cmp	r0, #0
   1352c:      	beq	0x1353c <wlxs_load_image+0xbd4> @ imm = #0x8
   13530:      	mov	r1, r5
   13534:      	pop	{r3, r4, r5, lr}
   13538:      	b	0x16958 <wlxs_input_group_notify_key+0x828> @ imm = #0x3418
   1353c:      	pop	{r3, r4, r5, pc}
   13540:      	push	{r4, lr}
   13544:      	mov	r4, r0
   13548:      	ldr	r0, [r0, #0x8]
   1354c:      	cmp	r0, #0
   13550:      	beq	0x13560 <wlxs_load_image+0xbf8> @ imm = #0x8
   13554:      	bl	0x15d98 <wlxs_input_group_notify_axis+0x104> @ imm = #0x283c
   13558:      	cmp	r0, #0
   1355c:      	beq	0x13588 <wlxs_load_image+0xc20> @ imm = #0x24
   13560:      	ldr	r0, [r4, #0x10]
   13564:      	cmp	r0, #0
   13568:      	popeq	{r4, pc}
   1356c:      	bl	0x16ef4 <wlxs_input_group_notify_touch_frame+0x2e8> @ imm = #0x3980
   13570:      	cmp	r0, #0
   13574:      	popne	{r4, pc}
   13578:      	ldr	r0, [r4, #0x10]
   1357c:      	ldr	r1, [r4, #0x14]
   13580:      	pop	{r4, lr}
   13584:      	b	0x16d98 <wlxs_input_group_notify_touch_frame+0x18c> @ imm = #0x380c
   13588:      	ldr	r0, [r4, #0x8]
   1358c:      	ldr	r1, [r4, #0x14]
   13590:      	bl	0x15d0c <wlxs_input_group_notify_axis+0x78> @ imm = #0x2774
   13594:      	b	0x13560 <wlxs_load_image+0xbf8> @ imm = #-0x3c
   13598:      	push	{r4, r5, r6, r7, r8, lr}
   1359c:      	sub	sp, sp, #8
   135a0:      	mov	r7, r0
   135a4:      	bl	0x12d48 <wlxs_load_image+0x3e0> @ imm = #-0x864
   135a8:      	ands	r4, r0, #1
   135ac:      	mov	r5, r0
   135b0:      	beq	0x13680 <wlxs_load_image+0xd18> @ imm = #0xc8
   135b4:      	ldr	r3, [r7, #0x8]
   135b8:      	cmp	r3, #0
   135bc:      	movne	r8, #0
   135c0:      	beq	0x13700 <wlxs_load_image+0xd98> @ imm = #0x138
   135c4:      	ands	r4, r5, #2
   135c8:      	beq	0x136a4 <wlxs_load_image+0xd3c> @ imm = #0xd4
   135cc:      	ldr	r0, [r7, #0xc]
   135d0:      	cmp	r0, #0
   135d4:      	beq	0x136f0 <wlxs_load_image+0xd88> @ imm = #0x114
   135d8:      	ands	r4, r5, #4
   135dc:      	beq	0x136c4 <wlxs_load_image+0xd5c> @ imm = #0xe0
   135e0:      	ldr	r1, [r7, #0x10]
   135e4:      	cmp	r1, #0
   135e8:      	beq	0x136e0 <wlxs_load_image+0xd78> @ imm = #0xf0
   135ec:      	ldr	r0, [r7, #0xc]
   135f0:      	cmp	r0, #0
   135f4:      	beq	0x13600 <wlxs_load_image+0xc98> @ imm = #0x4
   135f8:      	ldr	r1, [r7, #0x40]
   135fc:      	bl	0x15fe8 <wlxs_input_group_notify_axis+0x354> @ imm = #0x29e4
   13600:      	cmp	r8, #0
   13604:      	beq	0x13668 <wlxs_load_image+0xd00> @ imm = #0x5c
   13608:      	ldr	r4, [r7, #0x3c]
   1360c:      	cmp	r4, #0
   13610:      	addne	r6, r7, #56
   13614:      	bne	0x1363c <wlxs_load_image+0xcd4> @ imm = #0x20
   13618:      	b	0x13710 <wlxs_load_image+0xda8> @ imm = #0xf0
   1361c:      	mov	r0, r4
   13620:      	bl	0xc830 <wl_resource_from_link@plt> @ imm = #-0x6df8
   13624:      	mov	r1, #0
   13628:      	mov	r2, r5
   1362c:      	bl	0xca40 <wl_resource_post_event@plt> @ imm = #-0x6bf4
   13630:      	ldr	r4, [r4, #0x4]
   13634:      	cmp	r4, #0
   13638:      	beq	0x13710 <wlxs_load_image+0xda8> @ imm = #0xd0
   1363c:      	cmp	r4, r6
   13640:      	bne	0x1361c <wlxs_load_image+0xcb4> @ imm = #-0x2c
   13644:      	ldr	r2, [pc, #0xdc]         @ 0x13728 <wlxs_load_image+0xdc0>
   13648:      	mov	r0, #2
   1364c:      	str	r8, [sp]
   13650:      	mov	r3, r5
   13654:      	add	r1, pc, r2
   13658:      	mov	r2, r7
   1365c:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0xb23c
   13660:      	tst	r8, r5
   13664:      	bne	0x13670 <wlxs_load_image+0xd08> @ imm = #0x4
   13668:      	add	sp, sp, #8
   1366c:      	pop	{r4, r5, r6, r7, r8, pc}
   13670:      	mov	r0, r7
   13674:      	add	sp, sp, #8
   13678:      	pop	{r4, r5, r6, r7, r8, lr}
   1367c:      	b	0x13540 <wlxs_load_image+0xbd8> @ imm = #-0x144
   13680:      	ldr	r0, [r7, #0x8]
   13684:      	cmp	r0, #0
   13688:      	moveq	r8, r0
   1368c:      	beq	0x135c4 <wlxs_load_image+0xc5c> @ imm = #-0xd0
   13690:      	bl	0x15860 <wlxs_output_repaint+0x358> @ imm = #0x21c8
   13694:      	str	r4, [r7, #0x8]
   13698:      	ands	r4, r5, #2
   1369c:      	mov	r8, #1
   136a0:      	bne	0x135cc <wlxs_load_image+0xc64> @ imm = #-0xdc
   136a4:      	ldr	r0, [r7, #0xc]
   136a8:      	cmp	r0, #0
   136ac:      	beq	0x135d8 <wlxs_load_image+0xc70> @ imm = #-0xdc
   136b0:      	bl	0x15edc <wlxs_input_group_notify_axis+0x248> @ imm = #0x2824
   136b4:      	str	r4, [r7, #0xc]
   136b8:      	ands	r4, r5, #4
   136bc:      	orr	r8, r8, #2
   136c0:      	bne	0x135e0 <wlxs_load_image+0xc78> @ imm = #-0xe8
   136c4:      	ldr	r0, [r7, #0x10]
   136c8:      	cmp	r0, #0
   136cc:      	beq	0x135ec <wlxs_load_image+0xc84> @ imm = #-0xe8
   136d0:      	bl	0x166ec <wlxs_input_group_notify_key+0x5bc> @ imm = #0x3014
   136d4:      	orr	r8, r8, #4
   136d8:      	str	r4, [r7, #0x10]
   136dc:      	b	0x135ec <wlxs_load_image+0xc84> @ imm = #-0xf8
   136e0:      	bl	0x166b4 <wlxs_input_group_notify_key+0x584> @ imm = #0x2fcc
   136e4:      	orr	r8, r8, #4
   136e8:      	str	r0, [r7, #0x10]
   136ec:      	b	0x135ec <wlxs_load_image+0xc84> @ imm = #-0x108
   136f0:      	bl	0x15e90 <wlxs_input_group_notify_axis+0x1fc> @ imm = #0x2798
   136f4:      	orr	r8, r8, #2
   136f8:      	str	r0, [r7, #0xc]
   136fc:      	b	0x135d8 <wlxs_load_image+0xc70> @ imm = #-0x12c
   13700:      	bl	0x1589c <wlxs_output_repaint+0x394> @ imm = #0x2194
   13704:      	mov	r8, #1
   13708:      	str	r0, [r7, #0x8]
   1370c:      	b	0x135c4 <wlxs_load_image+0xc5c> @ imm = #-0x150
   13710:      	ldr	r6, [pc, #0x14]         @ 0x1372c <wlxs_load_image+0xdc4>
   13714:      	movw	r2, #0x1ca
   13718:      	ldr	r8, [pc, #0x10]         @ 0x13730 <wlxs_load_image+0xdc8>
   1371c:      	add	r0, pc, r6
   13720:      	add	r1, pc, r8
   13724:      	bl	0x1ea54 <npe_abort>     @ imm = #0xb328
   13728:      	andeq	sp, r0, r8, ror r9
   1372c:      	andeq	sp, r0, r8, lsr #17
   13730:      	andeq	sp, r0, r8, asr #16
   13734:      	push	{r4, lr}
   13738:      	mov	r4, r0
   1373c:      	ldr	r0, [r0, #0x8]
   13740:      	cmp	r0, #0
   13744:      	beq	0x13754 <wlxs_load_image+0xdec> @ imm = #0x8
   13748:      	bl	0x15d98 <wlxs_input_group_notify_axis+0x104> @ imm = #0x2648
   1374c:      	cmp	r0, #0
   13750:      	bne	0x13778 <wlxs_load_image+0xe10> @ imm = #0x20
   13754:      	ldr	r0, [r4, #0x10]
   13758:      	cmp	r0, #0
   1375c:      	popeq	{r4, pc}
   13760:      	bl	0x16ef4 <wlxs_input_group_notify_touch_frame+0x2e8> @ imm = #0x378c
   13764:      	cmp	r0, #0
   13768:      	popeq	{r4, pc}
   1376c:      	ldr	r0, [r4, #0x10]
   13770:      	pop	{r4, lr}
   13774:      	b	0x16ee4 <wlxs_input_group_notify_touch_frame+0x2d8> @ imm = #0x3768
   13778:      	ldr	r0, [r4, #0x8]
   1377c:      	bl	0x15d7c <wlxs_input_group_notify_axis+0xe8> @ imm = #0x25f8
   13780:      	b	0x13754 <wlxs_load_image+0xdec> @ imm = #-0x34
   13784:      	push	{r4, lr}
   13788:      	mov	r4, r0
   1378c:      	add	r0, r0, #4
   13790:      	bl	0xc590 <wl_list_init@plt> @ imm = #-0x7208
   13794:      	ldr	r3, [pc, #0x8]          @ 0x137a4 <wlxs_load_image+0xe3c>
   13798:      	add	r0, pc, r3
   1379c:      	str	r0, [r4, #0xc]
   137a0:      	pop	{r4, pc}
   137a4:      	andeq	r0, r0, r8, lsr r0
   137a8:      	ldr	r3, [r0]
   137ac:      	push	{r4, lr}
   137b0:      	cmp	r3, #0
   137b4:      	popeq	{r4, pc}
   137b8:      	mov	r4, r0
   137bc:      	mov	r0, #0
   137c0:      	str	r0, [r4], #4
   137c4:      	mov	r0, r4
   137c8:      	bl	0xc6d4 <wl_list_remove@plt> @ imm = #-0x70fc
   137cc:      	mov	r0, r4
   137d0:      	pop	{r4, lr}
   137d4:      	b	0xc590 <wl_list_init@plt> @ imm = #-0x724c
   137d8:      	cmp	r0, #0
   137dc:      	push	{r3, lr}
   137e0:      	beq	0x137f0 <wlxs_load_image+0xe88> @ imm = #0x8
   137e4:      	sub	r0, r0, #4
   137e8:      	pop	{r3, lr}
   137ec:      	b	0x137a8 <wlxs_load_image+0xe40> @ imm = #-0x4c
   137f0:      	ldr	r0, [pc, #0x10]         @ 0x13808 <wlxs_load_image+0xea0>
   137f4:      	movw	r2, #0x122
   137f8:      	ldr	r1, [pc, #0xc]          @ 0x1380c <wlxs_load_image+0xea4>
   137fc:      	add	r0, pc, r0
   13800:      	add	r1, pc, r1
   13804:      	bl	0x1ea54 <npe_abort>     @ imm = #0xb248
   13808:      	andeq	r12, r0, r8, lsr r1
   1380c:      	andeq	sp, r0, r8, ror #14
   13810:      	push	{r3, r4, r5, lr}
   13814:      	mov	r4, r1
   13818:      	mov	r5, r0
   1381c:      	bl	0x137a8 <wlxs_load_image+0xe40> @ imm = #-0x7c
   13820:      	cmp	r4, #0
   13824:      	popeq	{r3, r4, r5, pc}
   13828:      	mov	r1, r5
   1382c:      	ldr	r0, [r4]
   13830:      	str	r4, [r1], #4
   13834:      	pop	{r3, r4, r5, lr}
   13838:      	b	0xc86c <wl_list_insert@plt> @ imm = #-0x6fd4

0001383c <wlxs_input_group_set_keymap>:
   1383c:      	cmp	r0, #0
   13840:      	push	{r3, r4, r5, lr}
   13844:      	mov	r4, r1
   13848:      	beq	0x13878 <wlxs_input_group_set_keymap+0x3c> @ imm = #0x28
   1384c:      	cmp	r1, #0
   13850:      	beq	0x1389c <wlxs_input_group_set_keymap+0x60> @ imm = #0x44
   13854:      	ldr	r5, [r0, #0xc]
   13858:      	add	r0, r0, #64
   1385c:      	bl	0x13810 <wlxs_load_image+0xea8> @ imm = #-0x54
   13860:      	cmp	r5, #0
   13864:      	popeq	{r3, r4, r5, pc}
   13868:      	mov	r0, r5
   1386c:      	mov	r1, r4
   13870:      	pop	{r3, r4, r5, lr}
   13874:      	b	0x15fe8 <wlxs_input_group_notify_axis+0x354> @ imm = #0x276c
   13878:      	ldr	r2, [pc, #0x40]         @ 0x138c0 <wlxs_input_group_set_keymap+0x84>
   1387c:      	ldr	r12, [pc, #0x40]        @ 0x138c4 <wlxs_input_group_set_keymap+0x88>
   13880:      	ldr	lr, [pc, #0x40]         @ 0x138c8 <wlxs_input_group_set_keymap+0x8c>
   13884:      	add	r5, pc, r2
   13888:      	add	r0, pc, r12
   1388c:      	mov	r2, #324
   13890:      	add	r3, r5, #176
   13894:      	add	r1, pc, lr
   13898:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x71d8
   1389c:      	ldr	r3, [pc, #0x28]         @ 0x138cc <wlxs_input_group_set_keymap+0x90>
   138a0:      	movw	r2, #0x145
   138a4:      	ldr	r0, [pc, #0x24]         @ 0x138d0 <wlxs_input_group_set_keymap+0x94>
   138a8:      	ldr	r4, [pc, #0x24]         @ 0x138d4 <wlxs_input_group_set_keymap+0x98>
   138ac:      	add	r1, pc, r3
   138b0:      	add	r3, r1, #176
   138b4:      	add	r0, pc, r0
   138b8:      	add	r1, pc, r4
   138bc:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x71fc
   138c0:      	andeq	sp, r0, r12, asr #10
   138c4:      	andeq	r12, r0, r0, lsr #20
   138c8:      	ldrdeq	sp, lr, [r0], -r4
   138cc:      	andeq	sp, r0, r4, lsr #10
   138d0:      	andeq	r12, r0, r0, ror #1
   138d4:      	strheq	sp, [r0], -r0

000138d8 <wlxs_input_group_init>:
   138d8:      	push	{r4, r5, r6, lr}
   138dc:      	subs	r4, r0, #0
   138e0:      	mov	r5, r1
   138e4:      	mov	r6, r2
   138e8:      	beq	0x1396c <wlxs_input_group_init+0x94> @ imm = #0x7c
   138ec:      	mov	r1, #0
   138f0:      	mov	r2, #84
   138f4:      	bl	0xc680 <memset@plt>     @ imm = #-0x727c
   138f8:      	cmp	r6, #0
   138fc:      	beq	0x13990 <wlxs_input_group_init+0xb8> @ imm = #0x8c
   13900:      	mov	r0, r6
   13904:      	bl	0xcad0 <__strdup@plt>   @ imm = #-0x6e3c
   13908:      	mvn	r2, #-2147483648
   1390c:      	mov	r3, #-2147483648
   13910:      	str	r2, [r4, #0x1c]
   13914:      	str	r2, [r4, #0x18]
   13918:      	str	r3, [r4, #0x24]
   1391c:      	str	r3, [r4, #0x20]
   13920:      	str	r5, [r4, #0x14]
   13924:      	str	r0, [r4, #0x4]
   13928:      	add	r0, r4, #48
   1392c:      	bl	0xc590 <wl_list_init@plt> @ imm = #-0x73a4
   13930:      	add	r0, r4, #40
   13934:      	bl	0xc590 <wl_list_init@plt> @ imm = #-0x73ac
   13938:      	cmp	r5, #0
   1393c:      	ldrbne	r0, [r5, #0x9d]
   13940:      	ldrbne	r1, [r5, #0x9e]
   13944:      	strbne	r0, [r4, #0x50]
   13948:      	add	r0, r4, #56
   1394c:      	strbne	r1, [r4, #0x51]
   13950:      	bl	0xc590 <wl_list_init@plt> @ imm = #-0x73c8
   13954:      	add	r0, r4, #68
   13958:      	bl	0xc590 <wl_list_init@plt> @ imm = #-0x73d0
   1395c:      	ldr	r12, [pc, #0x50]        @ 0x139b4 <wlxs_input_group_init+0xdc>
   13960:      	add	r2, pc, r12
   13964:      	str	r2, [r4, #0x4c]
   13968:      	pop	{r4, r5, r6, pc}
   1396c:      	ldr	r3, [pc, #0x44]         @ 0x139b8 <wlxs_input_group_init+0xe0>
   13970:      	mov	r2, #340
   13974:      	ldr	r0, [pc, #0x40]         @ 0x139bc <wlxs_input_group_init+0xe4>
   13978:      	ldr	r12, [pc, #0x40]        @ 0x139c0 <wlxs_input_group_init+0xe8>
   1397c:      	add	r1, pc, r3
   13980:      	add	r3, r1, #204
   13984:      	add	r0, pc, r0
   13988:      	add	r1, pc, r12
   1398c:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x72cc
   13990:      	ldr	r4, [pc, #0x2c]         @ 0x139c4 <wlxs_input_group_init+0xec>
   13994:      	movw	r2, #0x157
   13998:      	ldr	r6, [pc, #0x28]         @ 0x139c8 <wlxs_input_group_init+0xf0>
   1399c:      	ldr	lr, [pc, #0x28]         @ 0x139cc <wlxs_input_group_init+0xf4>
   139a0:      	add	r5, pc, r4
   139a4:      	add	r0, pc, r6
   139a8:      	add	r3, r5, #204
   139ac:      	add	r1, pc, lr
   139b0:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x72f0
   139b4:      	<unknown>
   139b8:      	andeq	sp, r0, r4, asr r4
   139bc:      	andeq	r12, r0, r4, lsr #18
   139c0:      	andeq	sp, r0, r0, ror #11
   139c4:      	andeq	sp, r0, r0, lsr r4
   139c8:      	andeq	sp, r0, r4, ror #7
   139cc:      	strheq	sp, [r0], -r12

000139d0 <wlxs_input_group_find>:
   139d0:      	push	{r3, r4, r5, r6, r7, lr}
   139d4:      	lsr	r6, r2, #8
   139d8:      	lsr	r4, r2, #12
   139dc:      	orr	r7, r6, r3, lsl #24
   139e0:      	bic	r1, r3, #4080
   139e4:      	orr	r4, r4, r3, lsl #20
   139e8:      	subs	r12, r0, #0
   139ec:      	lsr	r5, r3, #12
   139f0:      	bic	r0, r1, #15
   139f4:      	ubfx	r3, r7, #0x0, #0xc
   139f8:      	bic	r4, r4, #255
   139fc:      	uxtb	r2, r2
   13a00:      	orr	r6, r0, r3
   13a04:      	orr	r7, r4, r2
   13a08:      	beq	0x13ac4 <wlxs_input_group_find+0xf4> @ imm = #0xb4
   13a0c:      	orrs	r0, r7, r6
   13a10:      	popeq	{r3, r4, r5, r6, r7, pc}
   13a14:      	ldr	r1, [r12, #0x34]
   13a18:      	cmp	r1, #0
   13a1c:      	addne	r12, r12, #48
   13a20:      	bne	0x13a34 <wlxs_input_group_find+0x64> @ imm = #0xc
   13a24:      	b	0x13aac <wlxs_input_group_find+0xdc> @ imm = #0x80
   13a28:      	ldr	r1, [r1, #0x4]
   13a2c:      	cmp	r1, #0
   13a30:      	beq	0x13a94 <wlxs_input_group_find+0xc4> @ imm = #0x5c
   13a34:      	cmp	r1, r12
   13a38:      	beq	0x13a8c <wlxs_input_group_find+0xbc> @ imm = #0x4c
   13a3c:      	ldrd	r2, r3, [r1, #16]
   13a40:      	bic	r0, r3, #4080
   13a44:      	lsr	r5, r2, #8
   13a48:      	bic	r0, r0, #15
   13a4c:      	orr	r4, r5, r3, lsl #24
   13a50:      	lsr	r5, r3, #8
   13a54:      	ubfx	r4, r4, #0x0, #0xc
   13a58:      	orr	r4, r0, r4
   13a5c:      	cmp	r6, r4
   13a60:      	bne	0x13a28 <wlxs_input_group_find+0x58> @ imm = #-0x40
   13a64:      	lsr	r5, r2, #12
   13a68:      	orr	r0, r5, r3, lsl #20
   13a6c:      	lsr	r5, r3, #12
   13a70:      	bic	r4, r0, #255
   13a74:      	uxtb	r3, r2
   13a78:      	orr	r2, r4, r3
   13a7c:      	cmp	r7, r2
   13a80:      	bne	0x13a28 <wlxs_input_group_find+0x58> @ imm = #-0x60
   13a84:      	mov	r0, r1
   13a88:      	pop	{r3, r4, r5, r6, r7, pc}
   13a8c:      	mov	r0, #0
   13a90:      	pop	{r3, r4, r5, r6, r7, pc}
   13a94:      	ldr	lr, [pc, #0x4c]         @ 0x13ae8 <wlxs_input_group_find+0x118>
   13a98:      	movw	r2, #0x192
   13a9c:      	ldr	r6, [pc, #0x48]         @ 0x13aec <wlxs_input_group_find+0x11c>
   13aa0:      	add	r0, pc, lr
   13aa4:      	add	r1, pc, r6
   13aa8:      	bl	0x1ea54 <npe_abort>     @ imm = #0xafa4
   13aac:      	ldr	r7, [pc, #0x3c]         @ 0x13af0 <wlxs_input_group_find+0x120>
   13ab0:      	movw	r2, #0x192
   13ab4:      	ldr	r12, [pc, #0x38]        @ 0x13af4 <wlxs_input_group_find+0x124>
   13ab8:      	add	r0, pc, r7
   13abc:      	add	r1, pc, r12
   13ac0:      	bl	0x1ea54 <npe_abort>     @ imm = #0xaf8c
   13ac4:      	ldr	r4, [pc, #0x2c]         @ 0x13af8 <wlxs_input_group_find+0x128>
   13ac8:      	movw	r2, #0x18e
   13acc:      	ldr	r0, [pc, #0x28]         @ 0x13afc <wlxs_input_group_find+0x12c>
   13ad0:      	ldr	r1, [pc, #0x28]         @ 0x13b00 <wlxs_input_group_find+0x130>
   13ad4:      	add	r5, pc, r4
   13ad8:      	add	r0, pc, r0
   13adc:      	add	r3, r5, #228
   13ae0:      	add	r1, pc, r1
   13ae4:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x7424
   13ae8:      	strdeq	sp, lr, [r0], -r0
   13aec:      	andeq	sp, r0, r4, asr #9
   13af0:      	andeq	sp, r0, r0, asr #9
   13af4:      	andeq	sp, r0, r12, lsr #9
   13af8:      	strdeq	sp, lr, [r0], -r12
   13afc:      	ldrdeq	r12, sp, [r0], -r0
   13b00:      	andeq	sp, r0, r8, lsl #9

00013b04 <wlxs_input_group_add>:
   13b04:      	push	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
   13b08:      	subs	r4, r0, #0
   13b0c:      	sub	sp, sp, #12
   13b10:      	mov	r6, r1
   13b14:      	beq	0x13c48 <wlxs_input_group_add+0x144> @ imm = #0x12c
   13b18:      	cmp	r1, #0
   13b1c:      	beq	0x13c24 <wlxs_input_group_add+0x120> @ imm = #0x100
   13b20:      	ldrd	r2, r3, [r1, #16]
   13b24:      	bl	0x139d0 <wlxs_input_group_find> @ imm = #-0x15c
   13b28:      	ldr	r11, [r6, #0x8]
   13b2c:      	rsbs	r10, r0, #1
   13b30:      	movlo	r10, #0
   13b34:      	cmp	r11, r4
   13b38:      	bne	0x13c00 <wlxs_input_group_add+0xfc> @ imm = #0xc0
   13b3c:      	cmp	r10, #0
   13b40:      	bne	0x13b98 <wlxs_input_group_add+0x94> @ imm = #0x50
   13b44:      	ldrd	r4, r5, [r6, #16]
   13b48:      	mov	r0, #2
   13b4c:      	ldr	r11, [pc, #0x118]       @ 0x13c6c <wlxs_input_group_add+0x168>
   13b50:      	bic	r3, r5, #4080
   13b54:      	ldr	r2, [r6, #0xc]
   13b58:      	lsr	r8, r4, #12
   13b5c:      	lsr	r7, r4, #8
   13b60:      	orr	r1, r8, r5, lsl #20
   13b64:      	orr	r5, r7, r5, lsl #24
   13b68:      	bic	r9, r1, #255
   13b6c:      	uxtb	r12, r4
   13b70:      	bic	lr, r3, #15
   13b74:      	ubfx	r6, r5, #0x0, #0xc
   13b78:      	orr	r4, r9, r12
   13b7c:      	orr	r3, lr, r6
   13b80:      	str	r4, [sp]
   13b84:      	add	r1, pc, r11
   13b88:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0xad10
   13b8c:      	mov	r0, r10
   13b90:      	add	sp, sp, #12
   13b94:      	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}
   13b98:      	ldr	r0, [r11, #0x30]
   13b9c:      	mov	r1, r6
   13ba0:      	bl	0xc86c <wl_list_insert@plt> @ imm = #-0x733c
   13ba4:      	ldrd	r4, r5, [r6, #16]
   13ba8:      	ldr	r2, [r6, #0xc]
   13bac:      	mov	r0, #2
   13bb0:      	bic	r3, r5, #4080
   13bb4:      	lsr	r8, r4, #12
   13bb8:      	lsr	r7, r4, #8
   13bbc:      	orr	r1, r8, r5, lsl #20
   13bc0:      	orr	r5, r7, r5, lsl #24
   13bc4:      	bic	r9, r1, #255
   13bc8:      	ldr	r1, [pc, #0xa0]         @ 0x13c70 <wlxs_input_group_add+0x16c>
   13bcc:      	uxtb	r12, r4
   13bd0:      	bic	r8, r3, #15
   13bd4:      	ubfx	r6, r5, #0x0, #0xc
   13bd8:      	orr	r4, r9, r12
   13bdc:      	orr	r3, r8, r6
   13be0:      	add	r1, pc, r1
   13be4:      	str	r4, [sp]
   13be8:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0xacb0
   13bec:      	mov	r0, r11
   13bf0:      	bl	0x13598 <wlxs_load_image+0xc30> @ imm = #-0x660
   13bf4:      	mov	r0, r10
   13bf8:      	add	sp, sp, #12
   13bfc:      	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}
   13c00:      	ldr	r0, [pc, #0x6c]         @ 0x13c74 <wlxs_input_group_add+0x170>
   13c04:      	movw	r2, #0x1e3
   13c08:      	ldr	lr, [pc, #0x68]         @ 0x13c78 <wlxs_input_group_add+0x174>
   13c0c:      	ldr	r11, [pc, #0x68]        @ 0x13c7c <wlxs_input_group_add+0x178>
   13c10:      	add	r10, pc, r0
   13c14:      	add	r3, r10, #252
   13c18:      	add	r0, pc, lr
   13c1c:      	add	r1, pc, r11
   13c20:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x7560
   13c24:      	ldr	r2, [pc, #0x54]         @ 0x13c80 <wlxs_input_group_add+0x17c>
   13c28:      	ldr	r7, [pc, #0x54]         @ 0x13c84 <wlxs_input_group_add+0x180>
   13c2c:      	ldr	r5, [pc, #0x54]         @ 0x13c88 <wlxs_input_group_add+0x184>
   13c30:      	add	r3, pc, r2
   13c34:      	add	r0, pc, r7
   13c38:      	movw	r2, #0x1de
   13c3c:      	add	r3, r3, #252
   13c40:      	add	r1, pc, r5
   13c44:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x7584
   13c48:      	ldr	r9, [pc, #0x3c]         @ 0x13c8c <wlxs_input_group_add+0x188>
   13c4c:      	movw	r2, #0x1dd
   13c50:      	ldr	r8, [pc, #0x38]         @ 0x13c90 <wlxs_input_group_add+0x18c>
   13c54:      	ldr	r6, [pc, #0x38]         @ 0x13c94 <wlxs_input_group_add+0x190>
   13c58:      	add	r12, pc, r9
   13c5c:      	add	r0, pc, r8
   13c60:      	add	r3, r12, #252
   13c64:      	add	r1, pc, r6
   13c68:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x75a8
   13c6c:      	andeq	sp, r0, r4, lsr #9
   13c70:      	andeq	sp, r0, r4, lsr r4
   13c74:      	andeq	sp, r0, r0, asr #3
   13c78:      	andeq	sp, r0, r4, ror #7
   13c7c:      	andeq	sp, r0, r12, asr #6
   13c80:      	andeq	sp, r0, r0, lsr #3
   13c84:      	andeq	sp, r0, r0, asr #7
   13c88:      	andeq	sp, r0, r8, lsr #6
   13c8c:      	andeq	sp, r0, r8, ror r1
   13c90:      	andeq	r12, r0, r12, asr #12
   13c94:      	andeq	sp, r0, r4, lsl #6

00013c98 <wlxs_input_device_destroy>:
   13c98:      	push	{r4, lr}
   13c9c:      	subs	r4, r0, #0
   13ca0:      	beq	0x13cc0 <wlxs_input_device_destroy+0x28> @ imm = #0x18
   13ca4:      	bl	0xc6d4 <wl_list_remove@plt> @ imm = #-0x75d8
   13ca8:      	ldr	r0, [r4, #0x8]
   13cac:      	bl	0x13598 <wlxs_load_image+0xc30> @ imm = #-0x71c
   13cb0:      	ldr	r3, [r4, #0x1c]
   13cb4:      	mov	r0, r4
   13cb8:      	blx	r3
   13cbc:      	pop	{r4, pc}
   13cc0:      	ldr	r0, [pc, #0x1c]         @ 0x13ce4 <wlxs_input_device_destroy+0x4c>
   13cc4:      	movw	r2, #0x1f5
   13cc8:      	ldr	r4, [pc, #0x18]         @ 0x13ce8 <wlxs_input_device_destroy+0x50>
   13ccc:      	ldr	r12, [pc, #0x18]        @ 0x13cec <wlxs_input_device_destroy+0x54>
   13cd0:      	add	r1, pc, r0
   13cd4:      	add	r3, r1, #276
   13cd8:      	add	r0, pc, r4
   13cdc:      	add	r1, pc, r12
   13ce0:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x7620
   13ce4:      	andeq	sp, r0, r0, lsl #2
   13ce8:      	andeq	sp, r0, r12, lsl r3
   13cec:      	andeq	sp, r0, r12, lsl #5

00013cf0 <wlxs_input_group_fini>:
   13cf0:      	push	{r4, r5, r6, lr}
   13cf4:      	subs	r6, r0, #0
   13cf8:      	beq	0x13dec <wlxs_input_group_fini+0xfc> @ imm = #0xec
   13cfc:      	ldr	r0, [r6, #0x34]
   13d00:      	cmp	r0, #0
   13d04:      	beq	0x13dd4 <wlxs_input_group_fini+0xe4> @ imm = #0xc8
   13d08:      	ldr	r4, [r0, #0x4]
   13d0c:      	cmp	r4, #0
   13d10:      	addne	r5, r6, #48
   13d14:      	bne	0x13d34 <wlxs_input_group_fini+0x44> @ imm = #0x18
   13d18:      	b	0x13dbc <wlxs_input_group_fini+0xcc> @ imm = #0x9c
   13d1c:      	bl	0x13c98 <wlxs_input_device_destroy> @ imm = #-0x8c
   13d20:      	ldr	r12, [r4, #0x4]
   13d24:      	cmp	r12, #0
   13d28:      	beq	0x13da4 <wlxs_input_group_fini+0xb4> @ imm = #0x74
   13d2c:      	mov	r0, r4
   13d30:      	mov	r4, r12
   13d34:      	cmp	r5, r0
   13d38:      	bne	0x13d1c <wlxs_input_group_fini+0x2c> @ imm = #-0x24
   13d3c:      	add	r0, r6, #56
   13d40:      	bl	0x1d570 <wlxs_unlink_list> @ imm = #0x9828
   13d44:      	add	r0, r6, #64
   13d48:      	bl	0x137a8 <wlxs_load_image+0xe40> @ imm = #-0x5a8
   13d4c:      	ldr	r0, [r6, #0x4]
   13d50:      	bl	0xc728 <free@plt>       @ imm = #-0x7630
   13d54:      	ldr	r3, [r6, #0x8]
   13d58:      	mov	r2, #0
   13d5c:      	str	r2, [r6, #0x4]
   13d60:      	cmp	r3, r2
   13d64:      	bne	0x13e34 <wlxs_input_group_fini+0x144> @ imm = #0xc8
   13d68:      	ldr	r0, [r6, #0xc]
   13d6c:      	cmp	r0, #0
   13d70:      	bne	0x13e10 <wlxs_input_group_fini+0x120> @ imm = #0x98
   13d74:      	ldr	r1, [r6, #0x10]
   13d78:      	cmp	r1, #0
   13d7c:      	popeq	{r4, r5, r6, pc}
   13d80:      	ldr	r4, [pc, #0xd0]         @ 0x13e58 <wlxs_input_group_fini+0x168>
   13d84:      	mov	r2, #388
   13d88:      	ldr	r6, [pc, #0xcc]         @ 0x13e5c <wlxs_input_group_fini+0x16c>
   13d8c:      	ldr	r12, [pc, #0xcc]        @ 0x13e60 <wlxs_input_group_fini+0x170>
   13d90:      	add	r5, pc, r4
   13d94:      	add	r0, pc, r6
   13d98:      	add	r3, r5, #304
   13d9c:      	add	r1, pc, r12
   13da0:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x76e0
   13da4:      	ldr	lr, [pc, #0xb8]         @ 0x13e64 <wlxs_input_group_fini+0x174>
   13da8:      	movw	r2, #0x175
   13dac:      	ldr	r3, [pc, #0xb4]         @ 0x13e68 <wlxs_input_group_fini+0x178>
   13db0:      	add	r0, pc, lr
   13db4:      	add	r1, pc, r3
   13db8:      	bl	0x1ea54 <npe_abort>     @ imm = #0xac94
   13dbc:      	ldr	r0, [pc, #0xa8]         @ 0x13e6c <wlxs_input_group_fini+0x17c>
   13dc0:      	movw	r2, #0x175
   13dc4:      	ldr	r1, [pc, #0xa4]         @ 0x13e70 <wlxs_input_group_fini+0x180>
   13dc8:      	add	r0, pc, r0
   13dcc:      	add	r1, pc, r1
   13dd0:      	bl	0x1ea54 <npe_abort>     @ imm = #0xac7c
   13dd4:      	ldr	r2, [pc, #0x98]         @ 0x13e74 <wlxs_input_group_fini+0x184>
   13dd8:      	ldr	r4, [pc, #0x98]         @ 0x13e78 <wlxs_input_group_fini+0x188>
   13ddc:      	add	r0, pc, r2
   13de0:      	movw	r2, #0x175
   13de4:      	add	r1, pc, r4
   13de8:      	bl	0x1ea54 <npe_abort>     @ imm = #0xac64
   13dec:      	ldr	r5, [pc, #0x88]         @ 0x13e7c <wlxs_input_group_fini+0x18c>
   13df0:      	movw	r2, #0x172
   13df4:      	ldr	r12, [pc, #0x84]        @ 0x13e80 <wlxs_input_group_fini+0x190>
   13df8:      	ldr	lr, [pc, #0x84]         @ 0x13e84 <wlxs_input_group_fini+0x194>
   13dfc:      	add	r6, pc, r5
   13e00:      	add	r0, pc, r12
   13e04:      	add	r3, r6, #304
   13e08:      	add	r1, pc, lr
   13e0c:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x774c
   13e10:      	ldr	lr, [pc, #0x70]         @ 0x13e88 <wlxs_input_group_fini+0x198>
   13e14:      	movw	r2, #0x183
   13e18:      	ldr	r0, [pc, #0x6c]         @ 0x13e8c <wlxs_input_group_fini+0x19c>
   13e1c:      	ldr	r1, [pc, #0x6c]         @ 0x13e90 <wlxs_input_group_fini+0x1a0>
   13e20:      	add	r3, pc, lr
   13e24:      	add	r0, pc, r0
   13e28:      	add	r3, r3, #304
   13e2c:      	add	r1, pc, r1
   13e30:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x7770
   13e34:      	ldr	r2, [pc, #0x58]         @ 0x13e94 <wlxs_input_group_fini+0x1a4>
   13e38:      	ldr	r5, [pc, #0x58]         @ 0x13e98 <wlxs_input_group_fini+0x1a8>
   13e3c:      	ldr	r6, [pc, #0x58]         @ 0x13e9c <wlxs_input_group_fini+0x1ac>
   13e40:      	add	r4, pc, r2
   13e44:      	add	r0, pc, r5
   13e48:      	movw	r2, #0x182
   13e4c:      	add	r3, r4, #304
   13e50:      	add	r1, pc, r6
   13e54:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x7794
   13e58:      	andeq	sp, r0, r0, asr #32
   13e5c:      	andeq	sp, r0, r0, lsl #6
   13e60:      	andeq	sp, r0, r12, asr #3
   13e64:      	andeq	sp, r0, r0, ror #3
   13e68:      	strheq	sp, [r0], -r4
   13e6c:      	andeq	sp, r0, r8, ror r2
   13e70:      	muleq	r0, r12, r1
   13e74:      	muleq	r0, r12, r1
   13e78:      	andeq	sp, r0, r4, lsl #3
   13e7c:      	ldrdeq	r12, sp, [r0], -r4
   13e80:      	andeq	r12, r0, r8, lsr #9
   13e84:      	andeq	sp, r0, r0, ror #2
   13e88:      	strheq	r12, [r0], -r0
   13e8c:      	andeq	sp, r0, r0, asr r2
   13e90:      	andeq	sp, r0, r12, lsr r1
   13e94:      	muleq	r0, r0, pc
   13e98:      	andeq	sp, r0, r0, lsl r2
   13e9c:      	andeq	sp, r0, r8, lsl r1
   13ea0:      	ldr	r12, [pc, #0xd0]        @ 0x13f78 <wlxs_input_group_fini+0x288>
   13ea4:      	push	{r4, r5, r6, r7, r8, lr}
   13ea8:      	add	r4, pc, r12
   13eac:      	ldr	lr, [pc, #0xc8]         @ 0x13f7c <wlxs_input_group_fini+0x28c>
   13eb0:      	mov	r5, r1
   13eb4:      	mov	r6, r2
   13eb8:      	mov	r1, r4
   13ebc:      	cmp	r2, #3
   13ec0:      	movhs	r2, #3
   13ec4:      	mov	r7, r0
   13ec8:      	ldr	r1, [r4, lr]
   13ecc:      	bl	0xc824 <wl_resource_create@plt> @ imm = #-0x76b0
   13ed0:      	subs	r4, r0, #0
   13ed4:      	beq	0x13f48 <wlxs_input_group_fini+0x258> @ imm = #0x6c
   13ed8:      	ldr	r0, [pc, #0xa0]         @ 0x13f80 <wlxs_input_group_fini+0x290>
   13edc:      	add	r7, pc, r0
   13ee0:      	mov	r0, r5
   13ee4:      	bl	0x12d48 <wlxs_load_image+0x3e0> @ imm = #-0x11a4
   13ee8:      	ldr	r1, [pc, #0x94]         @ 0x13f84 <wlxs_input_group_fini+0x294>
   13eec:      	mov	r3, r7
   13ef0:      	mov	r2, r5
   13ef4:      	add	r1, pc, r1
   13ef8:      	mov	r8, r0
   13efc:      	mov	r0, r4
   13f00:      	bl	0xc74c <wl_resource_set_implementation@plt> @ imm = #-0x77bc
   13f04:      	ldr	r0, [r5, #0x38]
   13f08:      	add	r1, r4, #16
   13f0c:      	str	r7, [r4, #0xc]
   13f10:      	bl	0xc86c <wl_list_insert@plt> @ imm = #-0x76ac
   13f14:      	mov	r0, r4
   13f18:      	mov	r2, r8
   13f1c:      	mov	r1, #0
   13f20:      	bl	0xca40 <wl_resource_post_event@plt> @ imm = #-0x74e8
   13f24:      	cmp	r6, #1
   13f28:      	popls	{r4, r5, r6, r7, r8, pc}
   13f2c:      	ldr	r2, [r5, #0x4]
   13f30:      	cmp	r2, #0
   13f34:      	beq	0x13f54 <wlxs_input_group_fini+0x264> @ imm = #0x18
   13f38:      	mov	r0, r4
   13f3c:      	mov	r1, #1
   13f40:      	pop	{r4, r5, r6, r7, r8, lr}
   13f44:      	b	0xca40 <wl_resource_post_event@plt> @ imm = #-0x750c
   13f48:      	mov	r0, r7
   13f4c:      	pop	{r4, r5, r6, r7, r8, lr}
   13f50:      	b	0xc4f4 <wl_client_post_no_memory@plt> @ imm = #-0x7a64
   13f54:      	ldr	r3, [pc, #0x2c]         @ 0x13f88 <wlxs_input_group_fini+0x298>
   13f58:      	mov	r2, #576
   13f5c:      	ldr	r6, [pc, #0x28]         @ 0x13f8c <wlxs_input_group_fini+0x29c>
   13f60:      	ldr	r12, [pc, #0x28]        @ 0x13f90 <wlxs_input_group_fini+0x2a0>
   13f64:      	add	r5, pc, r3
   13f68:      	add	r0, pc, r6
   13f6c:      	add	r3, r5, #328
   13f70:      	add	r1, pc, r12
   13f74:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x78b4
   13f78:      	andeq	r7, r1, r12, ror r11
   13f7c:      	andeq	r0, r0, r12, ror #4
   13f80:      	<unknown>
   13f84:      	andeq	r7, r1, r12, ror #29
   13f88:      	andeq	r12, r0, r12, ror #28
   13f8c:      	andeq	sp, r0, r8, asr #2
   13f90:      	strdeq	r12, sp, [r0], -r8

00013f94 <wlxs_get_pointer_surface>:
   13f94:      	cmp	r0, #0
   13f98:      	push	{r3, lr}
   13f9c:      	beq	0x13fc8 <wlxs_get_pointer_surface+0x34> @ imm = #0x24
   13fa0:      	ldr	r2, [pc, #0x44]         @ 0x13fec <wlxs_get_pointer_surface+0x58>
   13fa4:      	mov	r0, #1
   13fa8:      	ldr	r1, [pc, #0x40]         @ 0x13ff0 <wlxs_get_pointer_surface+0x5c>
   13fac:      	movw	r3, #0x24f
   13fb0:      	add	r12, pc, r2
   13fb4:      	add	r1, pc, r1
   13fb8:      	add	r2, r12, #380
   13fbc:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0xa8dc
   13fc0:      	mov	r0, #0
   13fc4:      	pop	{r3, pc}
   13fc8:      	ldr	r3, [pc, #0x24]         @ 0x13ff4 <wlxs_get_pointer_surface+0x60>
   13fcc:      	movw	r2, #0x24d
   13fd0:      	ldr	r0, [pc, #0x20]         @ 0x13ff8 <wlxs_get_pointer_surface+0x64>
   13fd4:      	ldr	r12, [pc, #0x20]        @ 0x13ffc <wlxs_get_pointer_surface+0x68>
   13fd8:      	add	lr, pc, r3
   13fdc:      	add	r0, pc, r0
   13fe0:      	add	r3, lr, #352
   13fe4:      	add	r1, pc, r12
   13fe8:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x7928
   13fec:      	andeq	r12, r0, r0, lsr #28
   13ff0:      	andeq	sp, r0, r8, lsl #2
   13ff4:      	strdeq	r12, sp, [r0], -r8
   13ff8:      	andeq	r12, r0, r12, asr #27
   13ffc:      	andeq	r12, r0, r4, lsl #31
   14000:      	push	{r4, r5, r6, r7, r8, r9, r10, lr}
   14004:      	mov	r5, r3
   14008:      	ldr	r3, [r3, #0x28]
   1400c:      	sub	sp, sp, #8
   14010:      	mov	r10, r0
   14014:      	mov	r8, r1
   14018:      	cmp	r3, #0
   1401c:      	mov	r7, r2
   14020:      	beq	0x140cc <wlxs_get_pointer_surface+0x138> @ imm = #0xa4
   14024:      	ldr	r0, [r0]
   14028:      	mov	r9, #1
   1402c:      	ldr	r2, [r5, #0x8]
   14030:      	ldr	r1, [r0, #0x28]
   14034:      	cmp	r2, #0
   14038:      	lsl	r9, r9, r1
   1403c:      	beq	0x140d4 <wlxs_get_pointer_surface+0x140> @ imm = #0x90
   14040:      	lsrs	r3, r2, #2
   14044:      	beq	0x140cc <wlxs_get_pointer_surface+0x138> @ imm = #0x80
   14048:      	mov	r1, #0
   1404c:      	mov	r4, r1
   14050:      	b	0x1407c <wlxs_get_pointer_surface+0xe8> @ imm = #0x24
   14054:      	ldm	r12, {r1, r2}
   14058:      	ldr	r3, [r12, #0xc]
   1405c:      	add	r2, r7, r2
   14060:      	add	r1, r8, r1
   14064:      	bl	0x14000 <wlxs_get_pointer_surface+0x6c> @ imm = #-0x6c
   14068:      	ldr	r2, [r5, #0x8]
   1406c:      	add	r4, r4, #1
   14070:      	cmp	r4, r2, lsr #2
   14074:      	mov	r1, r4
   14078:      	bhs	0x140cc <wlxs_get_pointer_surface+0x138> @ imm = #0x4c
   1407c:      	ldr	r3, [r5, #0x10]
   14080:      	mov	r0, r10
   14084:      	ldr	r12, [r3, r1, lsl #2]
   14088:      	cmp	r12, #0
   1408c:      	bne	0x14054 <wlxs_get_pointer_surface+0xc0> @ imm = #-0x40
   14090:      	ldr	r0, [r5, #0xe4]
   14094:      	tst	r9, r0
   14098:      	beq	0x1406c <wlxs_get_pointer_surface+0xd8> @ imm = #-0x34
   1409c:      	str	r5, [sp]
   140a0:      	mov	r2, r8
   140a4:      	ldr	r1, [r10, #0x4]
   140a8:      	mov	r3, r7
   140ac:      	ldr	r0, [r10]
   140b0:      	add	r4, r4, #1
   140b4:      	ldr	r6, [r10, #0x8]
   140b8:      	blx	r6
   140bc:      	ldr	r2, [r5, #0x8]
   140c0:      	mov	r1, r4
   140c4:      	cmp	r4, r2, lsr #2
   140c8:      	blo	0x1407c <wlxs_get_pointer_surface+0xe8> @ imm = #-0x54
   140cc:      	add	sp, sp, #8
   140d0:      	pop	{r4, r5, r6, r7, r8, r9, r10, pc}
   140d4:      	ldr	r2, [r5, #0xe4]
   140d8:      	tst	r9, r2
   140dc:      	beq	0x140cc <wlxs_get_pointer_surface+0x138> @ imm = #-0x18
   140e0:      	ldr	r1, [r10, #0x4]
   140e4:      	mov	r2, r8
   140e8:      	str	r5, [sp]
   140ec:      	mov	r3, r7
   140f0:      	ldr	r12, [r10, #0x8]
   140f4:      	blx	r12
   140f8:      	add	sp, sp, #8
   140fc:      	pop	{r4, r5, r6, r7, r8, r9, r10, pc}
   14100:      	ldr	r12, [pc, #0x8c]        @ 0x14194 <wlxs_get_pointer_surface+0x200>
   14104:      	push	{r3, r4, r5, r6, r7, lr}
   14108:      	add	r5, pc, r12
   1410c:      	ldr	lr, [pc, #0x84]         @ 0x14198 <wlxs_get_pointer_surface+0x204>
   14110:      	mov	r4, r1
   14114:      	mov	r6, r2
   14118:      	mov	r1, r5
   1411c:      	cmp	r2, #2
   14120:      	movhs	r2, #2
   14124:      	mov	r7, r0
   14128:      	ldr	r1, [r5, lr]
   1412c:      	bl	0xc824 <wl_resource_create@plt> @ imm = #-0x7910
   14130:      	subs	r5, r0, #0
   14134:      	beq	0x14188 <wlxs_get_pointer_surface+0x1f4> @ imm = #0x4c
   14138:      	ldr	r3, [pc, #0x5c]         @ 0x1419c <wlxs_get_pointer_surface+0x208>
   1413c:      	mov	r2, r4
   14140:      	mov	r1, #0
   14144:      	add	r3, pc, r3
   14148:      	bl	0xc74c <wl_resource_set_implementation@plt> @ imm = #-0x7a04
   1414c:      	mov	r0, r5
   14150:      	ldr	r7, [r4, #0x8]
   14154:      	bl	0xc9d4 <wl_resource_get_link@plt> @ imm = #-0x7788
   14158:      	mov	r1, r0
   1415c:      	mov	r0, r7
   14160:      	bl	0xc86c <wl_list_insert@plt> @ imm = #-0x78fc
   14164:      	ldr	r1, [r4, #0x18]
   14168:      	mov	r0, r5
   1416c:      	blx	r1
   14170:      	cmp	r6, #1
   14174:      	popls	{r3, r4, r5, r6, r7, pc}
   14178:      	mov	r0, r5
   1417c:      	mov	r1, #2
   14180:      	pop	{r3, r4, r5, r6, r7, lr}
   14184:      	b	0xca40 <wl_resource_post_event@plt> @ imm = #-0x774c
   14188:      	mov	r0, r7
   1418c:      	pop	{r3, r4, r5, r6, r7, lr}
   14190:      	b	0xc4f4 <wl_client_post_no_memory@plt> @ imm = #-0x7ca4
   14194:      	andeq	r7, r1, r12, lsl r9
   14198:      	andeq	r0, r0, r4, asr r2
   1419c:      	andeq	r0, r0, r4, asr r0
   141a0:      	add	r0, r0, #16
   141a4:      	b	0xc6d4 <wl_list_remove@plt> @ imm = #-0x7ad8
   141a8:      	push	{r4, r5, r6, lr}
   141ac:      	mov	r5, r1
   141b0:      	ldr	r1, [r1, #0x8]
   141b4:      	mov	r6, r0
   141b8:      	lsrs	r3, r1, #2
   141bc:      	beq	0x141f8 <wlxs_get_pointer_surface+0x264> @ imm = #0x34
   141c0:      	mov	r12, #0
   141c4:      	mov	r4, r12
   141c8:      	ldr	r2, [r5, #0x10]
   141cc:      	mov	r0, r6
   141d0:      	ldr	r3, [r2, r12, lsl #2]
   141d4:      	cmp	r3, #0
   141d8:      	beq	0x141e8 <wlxs_get_pointer_surface+0x254> @ imm = #0x8
   141dc:      	ldr	r1, [r3, #0xc]
   141e0:      	bl	0x141a8 <wlxs_get_pointer_surface+0x214> @ imm = #-0x40
   141e4:      	ldr	r1, [r5, #0x8]
   141e8:      	add	r4, r4, #1
   141ec:      	cmp	r4, r1, lsr #2
   141f0:      	mov	r12, r4
   141f4:      	blo	0x141c8 <wlxs_get_pointer_surface+0x234> @ imm = #-0x34
   141f8:      	ldr	r0, [r6, #0x28]
   141fc:      	ldr	r2, [r5, #0xe8]
   14200:      	cmp	r0, r2
   14204:      	popne	{r4, r5, r6, pc}
   14208:      	mov	r0, r5
   1420c:      	pop	{r4, r5, r6, lr}
   14210:      	b	0x1b9d8 <wlxs_surface_post_frame> @ imm = #0x77c0

00014214 <wlxs_buffer_init>:
   14214:      	cmp	r1, #0
   14218:      	mov	r3, r0
   1421c:      	str	r2, [r3, #0x10]
   14220:      	mov	r0, #0
   14224:      	str	r1, [r3, #0xc]
   14228:      	str	r0, [r3, #0x14]
   1422c:      	bxeq	lr
   14230:      	ldr	r2, [pc, #0x10]         @ 0x14248 <wlxs_buffer_init+0x34>
   14234:      	mov	r0, r1
   14238:      	mov	r1, r3
   1423c:      	add	r12, pc, r2
   14240:      	str	r12, [r3, #0x8]
   14244:      	b	0xc800 <wl_resource_add_destroy_listener@plt> @ imm = #-0x7a4c
   14248:      	andeq	r0, r0, r4, lsr r9

0001424c <wlxs_buffer_ref>:
   1424c:      	ldr	r2, [r0, #0x14]
   14250:      	add	r1, r2, #1
   14254:      	str	r1, [r0, #0x14]
   14258:      	bx	lr

0001425c <wlxs_buffer_get>:
   1425c:      	ldr	r1, [pc, #0x4]          @ 0x14268 <wlxs_buffer_get+0xc>
   14260:      	add	r1, pc, r1
   14264:      	b	0xc5c0 <wl_resource_get_destroy_listener@plt> @ imm = #-0x7cac
   14268:      	andeq	r0, r0, r0, lsl r9

0001426c <wlxs_output_fini>:
   1426c:      	push	{r4, lr}
   14270:      	subs	r4, r0, #0
   14274:      	beq	0x142a4 <wlxs_output_fini+0x38> @ imm = #0x28
   14278:      	ldr	r0, [r4, #0x14]
   1427c:      	cmp	r0, #0
   14280:      	beq	0x14288 <wlxs_output_fini+0x1c> @ imm = #0x0
   14284:      	bl	0xc884 <wl_global_destroy@plt> @ imm = #-0x7a08
   14288:      	add	r0, r4, #48
   1428c:      	bl	0x173c0 <wlxs_region_fini> @ imm = #0x312c
   14290:      	mov	r0, r4
   14294:      	bl	0xc6d4 <wl_list_remove@plt> @ imm = #-0x7bc8
   14298:      	add	r0, r4, #8
   1429c:      	pop	{r4, lr}
   142a0:      	b	0x1d570 <wlxs_unlink_list> @ imm = #0x92c8
   142a4:      	ldr	r0, [pc, #0x18]         @ 0x142c4 <wlxs_output_fini+0x58>
   142a8:      	mov	r2, #159
   142ac:      	ldr	r1, [pc, #0x14]         @ 0x142c8 <wlxs_output_fini+0x5c>
   142b0:      	ldr	r3, [pc, #0x14]         @ 0x142cc <wlxs_output_fini+0x60>
   142b4:      	add	r0, pc, r0
   142b8:      	add	r1, pc, r1
   142bc:      	add	r3, pc, r3
   142c0:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x7c00
   142c4:      	strdeq	sp, lr, [r0], -r0
   142c8:      	andeq	sp, r0, r0, asr #32
   142cc:      	andeq	r12, r0, r12, lsl #28

000142d0 <wlxs_output_get_width>:
   142d0:      	push	{r3, lr}
   142d4:      	subs	r3, r0, #0
   142d8:      	beq	0x142f4 <wlxs_output_get_width+0x24> @ imm = #0x14
   142dc:      	ldr	r1, [r3, #0x24]
   142e0:      	cmp	r1, #0
   142e4:      	beq	0x14318 <wlxs_output_get_width+0x48> @ imm = #0x2c
   142e8:      	ldr	r2, [r1]
   142ec:      	blx	r2
   142f0:      	pop	{r3, pc}
   142f4:      	ldr	r3, [pc, #0x40]         @ 0x1433c <wlxs_output_get_width+0x6c>
   142f8:      	mov	r2, #175
   142fc:      	ldr	r0, [pc, #0x3c]         @ 0x14340 <wlxs_output_get_width+0x70>
   14300:      	ldr	lr, [pc, #0x3c]         @ 0x14344 <wlxs_output_get_width+0x74>
   14304:      	add	r12, pc, r3
   14308:      	add	r0, pc, r0
   1430c:      	add	r3, r12, #20
   14310:      	add	r1, pc, lr
   14314:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x7c54
   14318:      	ldr	r0, [pc, #0x28]         @ 0x14348 <wlxs_output_get_width+0x78>
   1431c:      	mov	r2, #176
   14320:      	ldr	lr, [pc, #0x24]         @ 0x1434c <wlxs_output_get_width+0x7c>
   14324:      	ldr	r1, [pc, #0x24]         @ 0x14350 <wlxs_output_get_width+0x80>
   14328:      	add	r12, pc, r0
   1432c:      	add	r3, r12, #20
   14330:      	add	r0, pc, lr
   14334:      	add	r1, pc, r1
   14338:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x7c78
   1433c:      	andeq	r12, r0, r4, asr #27
   14340:      	muleq	r0, r12, r0
   14344:      	andeq	r12, r0, r8, ror #31
   14348:      	andeq	r12, r0, r0, lsr #27
   1434c:      	andeq	sp, r0, r4, lsl #1
   14350:      	andeq	r12, r0, r4, asr #31

00014354 <wlxs_output_get_height>:
   14354:      	push	{r3, lr}
   14358:      	subs	r3, r0, #0
   1435c:      	beq	0x14378 <wlxs_output_get_height+0x24> @ imm = #0x14
   14360:      	ldr	r1, [r3, #0x24]
   14364:      	cmp	r1, #0
   14368:      	beq	0x1439c <wlxs_output_get_height+0x48> @ imm = #0x2c
   1436c:      	ldr	r2, [r1, #0x4]
   14370:      	blx	r2
   14374:      	pop	{r3, pc}
   14378:      	ldr	r3, [pc, #0x40]         @ 0x143c0 <wlxs_output_get_height+0x6c>
   1437c:      	mov	r2, #183
   14380:      	ldr	r0, [pc, #0x3c]         @ 0x143c4 <wlxs_output_get_height+0x70>
   14384:      	ldr	lr, [pc, #0x3c]         @ 0x143c8 <wlxs_output_get_height+0x74>
   14388:      	add	r12, pc, r3
   1438c:      	add	r0, pc, r0
   14390:      	add	r3, r12, #44
   14394:      	add	r1, pc, lr
   14398:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x7cd8
   1439c:      	ldr	r0, [pc, #0x28]         @ 0x143cc <wlxs_output_get_height+0x78>
   143a0:      	mov	r2, #184
   143a4:      	ldr	lr, [pc, #0x24]         @ 0x143d0 <wlxs_output_get_height+0x7c>
   143a8:      	ldr	r1, [pc, #0x24]         @ 0x143d4 <wlxs_output_get_height+0x80>
   143ac:      	add	r12, pc, r0
   143b0:      	add	r3, r12, #44
   143b4:      	add	r0, pc, lr
   143b8:      	add	r1, pc, r1
   143bc:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x7cfc
   143c0:      	andeq	r12, r0, r0, asr #26
   143c4:      	andeq	sp, r0, r8, lsl r0
   143c8:      	andeq	r12, r0, r4, ror #30
   143cc:      	andeq	r12, r0, r12, lsl sp
   143d0:      	andeq	sp, r0, r0
   143d4:      	andeq	r12, r0, r0, asr #30

000143d8 <wlxs_output_init>:
   143d8:      	push	{r4, r5, r6, r7, r8, lr}
   143dc:      	subs	r4, r0, #0
   143e0:      	mov	r5, r1
   143e4:      	ldr	r1, [pc, #0x12c]        @ 0x14518 <wlxs_output_init+0x140>
   143e8:      	sub	sp, sp, #8
   143ec:      	mov	r12, r2
   143f0:      	add	r1, pc, r1
   143f4:      	beq	0x144ac <wlxs_output_init+0xd4> @ imm = #0xb0
   143f8:      	cmp	r5, #0
   143fc:      	beq	0x144f4 <wlxs_output_init+0x11c> @ imm = #0xf0
   14400:      	cmp	r2, #0
   14404:      	beq	0x144d0 <wlxs_output_init+0xf8> @ imm = #0xc4
   14408:      	ldr	lr, [pc, #0x10c]        @ 0x1451c <wlxs_output_init+0x144>
   1440c:      	mov	r3, r4
   14410:      	ldr	r0, [r5]
   14414:      	mov	r2, #2
   14418:      	ldr	r7, [pc, #0x100]        @ 0x14520 <wlxs_output_init+0x148>
   1441c:      	add	r6, r4, #48
   14420:      	str	r12, [r4, #0x18]
   14424:      	str	r5, [r4, #0x2c]
   14428:      	add	r8, pc, r7
   1442c:      	str	r0, [r4, #0x10]
   14430:      	ldr	r1, [r1, lr]
   14434:      	str	r8, [sp]
   14438:      	bl	0xc89c <wl_global_create@plt> @ imm = #-0x7ba4
   1443c:      	str	r0, [r4, #0x14]
   14440:      	mov	r0, r4
   14444:      	bl	0xc590 <wl_list_init@plt> @ imm = #-0x7ebc
   14448:      	add	r0, r4, #8
   1444c:      	bl	0xc590 <wl_list_init@plt> @ imm = #-0x7ec4
   14450:      	mov	r0, r6
   14454:      	bl	0x1737c <wlxs_region_init> @ imm = #0x2f20
   14458:      	mov	r1, r4
   1445c:      	mov	r0, r5
   14460:      	bl	0xe454 <_start+0x1538>  @ imm = #-0x6014
   14464:      	mov	r0, r4
   14468:      	ldr	r8, [r4, #0x1c]
   1446c:      	ldr	r7, [r4, #0x20]
   14470:      	bl	0x142d0 <wlxs_output_get_width> @ imm = #-0x1a8
   14474:      	mov	r5, r0
   14478:      	mov	r0, r4
   1447c:      	bl	0x14354 <wlxs_output_get_height> @ imm = #-0x130
   14480:      	mov	r1, r8
   14484:      	mov	r2, r7
   14488:      	mov	r3, r5
   1448c:      	str	r0, [sp]
   14490:      	mov	r0, r6
   14494:      	bl	0x17e5c <wlxs_region_union> @ imm = #0x39c0
   14498:      	ldr	r0, [r4, #0x14]
   1449c:      	adds	r0, r0, #0
   144a0:      	movne	r0, #1
   144a4:      	add	sp, sp, #8
   144a8:      	pop	{r4, r5, r6, r7, r8, pc}
   144ac:      	ldr	r7, [pc, #0x70]         @ 0x14524 <wlxs_output_init+0x14c>
   144b0:      	mov	r2, #130
   144b4:      	ldr	r0, [pc, #0x6c]         @ 0x14528 <wlxs_output_init+0x150>
   144b8:      	ldr	r4, [pc, #0x6c]         @ 0x1452c <wlxs_output_init+0x154>
   144bc:      	add	r5, pc, r7
   144c0:      	add	r0, pc, r0
   144c4:      	add	r3, r5, #68
   144c8:      	add	r1, pc, r4
   144cc:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x7e0c
   144d0:      	ldr	r3, [pc, #0x58]         @ 0x14530 <wlxs_output_init+0x158>
   144d4:      	mov	r2, #132
   144d8:      	ldr	r12, [pc, #0x54]        @ 0x14534 <wlxs_output_init+0x15c>
   144dc:      	ldr	r1, [pc, #0x54]         @ 0x14538 <wlxs_output_init+0x160>
   144e0:      	add	r4, pc, r3
   144e4:      	add	r0, pc, r12
   144e8:      	add	r3, r4, #68
   144ec:      	add	r1, pc, r1
   144f0:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x7e30
   144f4:      	ldr	r2, [pc, #0x40]         @ 0x1453c <wlxs_output_init+0x164>
   144f8:      	ldr	r6, [pc, #0x40]         @ 0x14540 <wlxs_output_init+0x168>
   144fc:      	ldr	r8, [pc, #0x40]         @ 0x14544 <wlxs_output_init+0x16c>
   14500:      	add	lr, pc, r2
   14504:      	add	r0, pc, r6
   14508:      	mov	r2, #131
   1450c:      	add	r3, lr, #68
   14510:      	add	r1, pc, r8
   14514:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x7e54
   14518:      	andeq	r7, r1, r4, lsr r6
   1451c:      	andeq	r0, r0, r4, asr r2
   14520:      	<unknown>
   14524:      	andeq	r12, r0, r12, lsl #24
   14528:      	andeq	r12, r0, r4, ror #29
   1452c:      	andeq	r12, r0, r0, lsr lr
   14530:      	andeq	r12, r0, r8, ror #23
   14534:      	andeq	r12, r0, r0, lsr #28
   14538:      	andeq	r12, r0, r12, lsl #28
   1453c:      	andeq	r12, r0, r8, asr #23
   14540:      	andeq	lr, r0, r8, lsl r5
   14544:      	andeq	r12, r0, r8, ror #27
   14548:      	subs	r12, r0, #0
   1454c:      	str	lr, [sp, #-0x4]!
   14550:      	sub	sp, sp, #12
   14554:      	beq	0x1457c <wlxs_output_init+0x1a4> @ imm = #0x20
   14558:      	ldr	r12, [r12, #0x24]
   1455c:      	cmp	r12, #0
   14560:      	beq	0x145a0 <wlxs_output_init+0x1c8> @ imm = #0x38
   14564:      	ldr	lr, [sp, #0x10]
   14568:      	str	lr, [sp]
   1456c:      	ldr	r12, [r12, #0x8]
   14570:      	blx	r12
   14574:      	add	sp, sp, #12
   14578:      	ldr	pc, [sp], #4
   1457c:      	ldr	r2, [pc, #0x40]         @ 0x145c4 <wlxs_output_init+0x1ec>
   14580:      	ldr	r3, [pc, #0x40]         @ 0x145c8 <wlxs_output_init+0x1f0>
   14584:      	ldr	r1, [pc, #0x40]         @ 0x145cc <wlxs_output_init+0x1f4>
   14588:      	add	r12, pc, r2
   1458c:      	add	r0, pc, r3
   14590:      	mov	r2, #190
   14594:      	add	r3, r12, #88
   14598:      	add	r1, pc, r1
   1459c:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x7edc
   145a0:      	ldr	r3, [pc, #0x28]         @ 0x145d0 <wlxs_output_init+0x1f8>
   145a4:      	mov	r2, #191
   145a8:      	ldr	r0, [pc, #0x24]         @ 0x145d4 <wlxs_output_init+0x1fc>
   145ac:      	ldr	lr, [pc, #0x24]         @ 0x145d8 <wlxs_output_init+0x200>
   145b0:      	add	r1, pc, r3
   145b4:      	add	r3, r1, #88
   145b8:      	add	r0, pc, r0
   145bc:      	add	r1, pc, lr
   145c0:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x7f00
   145c4:      	andeq	r12, r0, r0, asr #22
   145c8:      	andeq	r12, r0, r8, lsl lr
   145cc:      	andeq	r12, r0, r0, ror #26
   145d0:      	andeq	r12, r0, r8, lsl r11
   145d4:      	strdeq	r12, sp, [r0], -r12
   145d8:      	andeq	r12, r0, r12, lsr sp

000145dc <wlxs_output_trigger_update>:
   145dc:      	push	{r3, lr}
   145e0:      	subs	r3, r0, #0
   145e4:      	beq	0x14600 <wlxs_output_trigger_update+0x24> @ imm = #0x14
   145e8:      	ldr	r1, [r3, #0x24]
   145ec:      	cmp	r1, #0
   145f0:      	beq	0x14624 <wlxs_output_trigger_update+0x48> @ imm = #0x2c
   145f4:      	ldr	r2, [r1, #0xc]
   145f8:      	blx	r2
   145fc:      	pop	{r3, pc}
   14600:      	ldr	r3, [pc, #0x40]         @ 0x14648 <wlxs_output_trigger_update+0x6c>
   14604:      	mov	r2, #198
   14608:      	ldr	r0, [pc, #0x3c]         @ 0x1464c <wlxs_output_trigger_update+0x70>
   1460c:      	ldr	lr, [pc, #0x3c]         @ 0x14650 <wlxs_output_trigger_update+0x74>
   14610:      	add	r12, pc, r3
   14614:      	add	r0, pc, r0
   14618:      	add	r3, r12, #108
   1461c:      	add	r1, pc, lr
   14620:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x7f60
   14624:      	ldr	r0, [pc, #0x28]         @ 0x14654 <wlxs_output_trigger_update+0x78>
   14628:      	mov	r2, #199
   1462c:      	ldr	lr, [pc, #0x24]         @ 0x14658 <wlxs_output_trigger_update+0x7c>
   14630:      	ldr	r1, [pc, #0x24]         @ 0x1465c <wlxs_output_trigger_update+0x80>
   14634:      	add	r12, pc, r0
   14638:      	add	r3, r12, #108
   1463c:      	add	r0, pc, lr
   14640:      	add	r1, pc, r1
   14644:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x7f84
   14648:      	strheq	r12, [r0], -r8
   1464c:      	muleq	r0, r0, sp
   14650:      	ldrdeq	r12, sp, [r0], -r12
   14654:      	muleq	r0, r4, r10
   14658:      	andeq	r12, r0, r8, ror sp
   1465c:      	strheq	r12, [r0], -r8
   14660:      	push	{r3, lr}
   14664:      	subs	r3, r0, #0
   14668:      	beq	0x14684 <wlxs_output_trigger_update+0xa8> @ imm = #0x14
   1466c:      	ldr	r2, [r3, #0x24]
   14670:      	cmp	r2, #0
   14674:      	beq	0x146a8 <wlxs_output_trigger_update+0xcc> @ imm = #0x2c
   14678:      	ldr	r12, [r2, #0x10]
   1467c:      	blx	r12
   14680:      	pop	{r3, pc}
   14684:      	ldr	r3, [pc, #0x40]         @ 0x146cc <wlxs_output_trigger_update+0xf0>
   14688:      	mov	r2, #205
   1468c:      	ldr	r0, [pc, #0x3c]         @ 0x146d0 <wlxs_output_trigger_update+0xf4>
   14690:      	ldr	lr, [pc, #0x3c]         @ 0x146d4 <wlxs_output_trigger_update+0xf8>
   14694:      	add	r1, pc, r3
   14698:      	add	r3, r1, #136
   1469c:      	add	r0, pc, r0
   146a0:      	add	r1, pc, lr
   146a4:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x7fe4
   146a8:      	ldr	r0, [pc, #0x28]         @ 0x146d8 <wlxs_output_trigger_update+0xfc>
   146ac:      	mov	r2, #206
   146b0:      	ldr	lr, [pc, #0x24]         @ 0x146dc <wlxs_output_trigger_update+0x100>
   146b4:      	ldr	r12, [pc, #0x24]        @ 0x146e0 <wlxs_output_trigger_update+0x104>
   146b8:      	add	r1, pc, r0
   146bc:      	add	r3, r1, #136
   146c0:      	add	r0, pc, lr
   146c4:      	add	r1, pc, r12
   146c8:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x8008
   146cc:      	andeq	r12, r0, r4, lsr r10
   146d0:      	andeq	r12, r0, r8, lsl #26
   146d4:      	andeq	r12, r0, r8, asr r12
   146d8:      	andeq	r12, r0, r0, lsl r10
   146dc:      	strdeq	r12, sp, [r0], -r4
   146e0:      	andeq	r12, r0, r4, lsr r12

000146e4 <wlxs_output_create_buffer>:
   146e4:      	push	{r4, r5, lr}
   146e8:      	subs	r4, r0, #0
   146ec:      	sub	sp, sp, #12
   146f0:      	beq	0x14730 <wlxs_output_create_buffer+0x4c> @ imm = #0x38
   146f4:      	ldr	r12, [r4, #0x24]
   146f8:      	cmp	r12, #0
   146fc:      	beq	0x14754 <wlxs_output_create_buffer+0x70> @ imm = #0x50
   14700:      	ldr	lr, [sp, #0x18]
   14704:      	str	lr, [sp]
   14708:      	ldr	r5, [r12, #0x14]
   1470c:      	blx	r5
   14710:      	subs	r5, r0, #0
   14714:      	beq	0x14724 <wlxs_output_create_buffer+0x40> @ imm = #0x8
   14718:      	mov	r2, r4
   1471c:      	mov	r1, #0
   14720:      	bl	0x14214 <wlxs_buffer_init> @ imm = #-0x514
   14724:      	mov	r0, r5
   14728:      	add	sp, sp, #12
   1472c:      	pop	{r4, r5, pc}
   14730:      	ldr	r2, [pc, #0x40]         @ 0x14778 <wlxs_output_create_buffer+0x94>
   14734:      	ldr	lr, [pc, #0x40]         @ 0x1477c <wlxs_output_create_buffer+0x98>
   14738:      	ldr	r5, [pc, #0x40]         @ 0x14780 <wlxs_output_create_buffer+0x9c>
   1473c:      	add	r12, pc, r2
   14740:      	add	r0, pc, lr
   14744:      	mov	r2, #213
   14748:      	add	r3, r12, #164
   1474c:      	add	r1, pc, r5
   14750:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x8090
   14754:      	ldr	r3, [pc, #0x28]         @ 0x14784 <wlxs_output_create_buffer+0xa0>
   14758:      	mov	r2, #214
   1475c:      	ldr	r0, [pc, #0x24]         @ 0x14788 <wlxs_output_create_buffer+0xa4>
   14760:      	ldr	r4, [pc, #0x24]         @ 0x1478c <wlxs_output_create_buffer+0xa8>
   14764:      	add	r1, pc, r3
   14768:      	add	r3, r1, #164
   1476c:      	add	r0, pc, r0
   14770:      	add	r1, pc, r4
   14774:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x80b4
   14778:      	andeq	r12, r0, r12, lsl #19
   1477c:      	andeq	r12, r0, r4, ror #24
   14780:      	andeq	r12, r0, r12, lsr #23
   14784:      	andeq	r12, r0, r4, ror #18
   14788:      	andeq	r12, r0, r8, asr #24
   1478c:      	andeq	r12, r0, r8, lsl #23
   14790:      	push	{r4, r5, r6, r7, r8, r9, lr}
   14794:      	subs	r6, r0, #0
   14798:      	sub	sp, sp, #12
   1479c:      	mov	r4, r1
   147a0:      	beq	0x148cc <wlxs_output_create_buffer+0x1e8> @ imm = #0x124
   147a4:      	ldr	r3, [r6, #0x24]
   147a8:      	cmp	r3, #0
   147ac:      	beq	0x148a8 <wlxs_output_create_buffer+0x1c4> @ imm = #0xf4
   147b0:      	mov	r0, r1
   147b4:      	bl	0x1425c <wlxs_buffer_get> @ imm = #-0x560
   147b8:      	subs	r5, r0, #0
   147bc:      	mov	r0, r4
   147c0:      	beq	0x1480c <wlxs_output_create_buffer+0x128> @ imm = #0x44
   147c4:      	bl	0xc6b0 <wl_shm_buffer_get@plt> @ imm = #-0x811c
   147c8:      	cmp	r0, #0
   147cc:      	beq	0x147dc <wlxs_output_create_buffer+0xf8> @ imm = #0x8
   147d0:      	mov	r0, r5
   147d4:      	add	sp, sp, #12
   147d8:      	pop	{r4, r5, r6, r7, r8, r9, pc}
   147dc:      	ldr	r0, [r5, #0x10]
   147e0:      	cmp	r0, r6
   147e4:      	bne	0x14938 <wlxs_output_create_buffer+0x254> @ imm = #0x14c
   147e8:      	ldr	r1, [r0, #0x24]
   147ec:      	ldr	r2, [r1, #0x1c]
   147f0:      	cmp	r2, #0
   147f4:      	beq	0x148f0 <wlxs_output_create_buffer+0x20c> @ imm = #0xf4
   147f8:      	mov	r0, r5
   147fc:      	blx	r2
   14800:      	mov	r0, r5
   14804:      	add	sp, sp, #12
   14808:      	pop	{r4, r5, r6, r7, r8, r9, pc}
   1480c:      	bl	0xc6b0 <wl_shm_buffer_get@plt> @ imm = #-0x8164
   14810:      	ldr	r3, [r6, #0x24]
   14814:      	subs	r5, r0, #0
   14818:      	beq	0x14888 <wlxs_output_create_buffer+0x1a4> @ imm = #0x68
   1481c:      	ldr	r7, [r3, #0x14]
   14820:      	cmp	r7, #0
   14824:      	beq	0x14914 <wlxs_output_create_buffer+0x230> @ imm = #0xe8
   14828:      	bl	0xc4c4 <wl_shm_buffer_get_width@plt> @ imm = #-0x836c
   1482c:      	mov	r9, r0
   14830:      	mov	r0, r5
   14834:      	bl	0xc83c <wl_shm_buffer_get_height@plt> @ imm = #-0x8000
   14838:      	mov	r8, r0
   1483c:      	mov	r0, r5
   14840:      	bl	0xcadc <wl_shm_buffer_get_format@plt> @ imm = #-0x7d6c
   14844:      	mov	r12, #1
   14848:      	mov	r1, r9
   1484c:      	mov	r2, r8
   14850:      	str	r12, [sp]
   14854:      	mov	r3, r0
   14858:      	mov	r0, r6
   1485c:      	blx	r7
   14860:      	mov	r5, r0
   14864:      	cmp	r5, #0
   14868:      	beq	0x147d0 <wlxs_output_create_buffer+0xec> @ imm = #-0xa0
   1486c:      	mov	r0, r5
   14870:      	mov	r1, r4
   14874:      	mov	r2, r6
   14878:      	bl	0x14214 <wlxs_buffer_init> @ imm = #-0x66c
   1487c:      	mov	r0, r5
   14880:      	add	sp, sp, #12
   14884:      	pop	{r4, r5, r6, r7, r8, r9, pc}
   14888:      	ldr	r2, [r3, #0x18]
   1488c:      	cmp	r2, #0
   14890:      	beq	0x1495c <wlxs_output_create_buffer+0x278> @ imm = #0xc4
   14894:      	mov	r0, r6
   14898:      	mov	r1, r4
   1489c:      	blx	r2
   148a0:      	mov	r5, r0
   148a4:      	b	0x14864 <wlxs_output_create_buffer+0x180> @ imm = #-0x48
   148a8:      	ldr	r3, [pc, #0xd0]         @ 0x14980 <wlxs_output_create_buffer+0x29c>
   148ac:      	mov	r2, #227
   148b0:      	ldr	r0, [pc, #0xcc]         @ 0x14984 <wlxs_output_create_buffer+0x2a0>
   148b4:      	ldr	r7, [pc, #0xcc]         @ 0x14988 <wlxs_output_create_buffer+0x2a4>
   148b8:      	add	r1, pc, r3
   148bc:      	add	r3, r1, #192
   148c0:      	add	r0, pc, r0
   148c4:      	add	r1, pc, r7
   148c8:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x8208
   148cc:      	ldr	r2, [pc, #0xb8]         @ 0x1498c <wlxs_output_create_buffer+0x2a8>
   148d0:      	ldr	r8, [pc, #0xb8]         @ 0x14990 <wlxs_output_create_buffer+0x2ac>
   148d4:      	ldr	r12, [pc, #0xb8]        @ 0x14994 <wlxs_output_create_buffer+0x2b0>
   148d8:      	add	r9, pc, r2
   148dc:      	add	r0, pc, r8
   148e0:      	mov	r2, #226
   148e4:      	add	r3, r9, #192
   148e8:      	add	r1, pc, r12
   148ec:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x822c
   148f0:      	ldr	r7, [pc, #0xa0]         @ 0x14998 <wlxs_output_create_buffer+0x2b4>
   148f4:      	mov	r2, #256
   148f8:      	ldr	r9, [pc, #0x9c]         @ 0x1499c <wlxs_output_create_buffer+0x2b8>
   148fc:      	ldr	r12, [pc, #0x9c]        @ 0x149a0 <wlxs_output_create_buffer+0x2bc>
   14900:      	add	r8, pc, r7
   14904:      	add	r0, pc, r9
   14908:      	add	r3, r8, #192
   1490c:      	add	r1, pc, r12
   14910:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x8250
   14914:      	ldr	lr, [pc, #0x88]         @ 0x149a4 <wlxs_output_create_buffer+0x2c0>
   14918:      	mov	r2, #236
   1491c:      	ldr	r4, [pc, #0x84]         @ 0x149a8 <wlxs_output_create_buffer+0x2c4>
   14920:      	ldr	r5, [pc, #0x84]         @ 0x149ac <wlxs_output_create_buffer+0x2c8>
   14924:      	add	r6, pc, lr
   14928:      	add	r0, pc, r4
   1492c:      	add	r3, r6, #192
   14930:      	add	r1, pc, r5
   14934:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x8274
   14938:      	ldr	lr, [pc, #0x70]         @ 0x149b0 <wlxs_output_create_buffer+0x2cc>
   1493c:      	mov	r2, #255
   14940:      	ldr	r4, [pc, #0x6c]         @ 0x149b4 <wlxs_output_create_buffer+0x2d0>
   14944:      	ldr	r5, [pc, #0x6c]         @ 0x149b8 <wlxs_output_create_buffer+0x2d4>
   14948:      	add	r6, pc, lr
   1494c:      	add	r0, pc, r4
   14950:      	add	r3, r6, #192
   14954:      	add	r1, pc, r5
   14958:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x8298
   1495c:      	ldr	r0, [pc, #0x58]         @ 0x149bc <wlxs_output_create_buffer+0x2d8>
   14960:      	mov	r2, #244
   14964:      	ldr	r7, [pc, #0x54]         @ 0x149c0 <wlxs_output_create_buffer+0x2dc>
   14968:      	ldr	r8, [pc, #0x54]         @ 0x149c4 <wlxs_output_create_buffer+0x2e0>
   1496c:      	add	r1, pc, r0
   14970:      	add	r3, r1, #192
   14974:      	add	r0, pc, r7
   14978:      	add	r1, pc, r8
   1497c:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x82bc
   14980:      	andeq	r12, r0, r0, lsl r8
   14984:      	strdeq	r12, sp, [r0], -r4
   14988:      	andeq	r12, r0, r4, lsr r10
   1498c:      	strdeq	r12, sp, [r0], -r0
   14990:      	andeq	r12, r0, r8, asr #21
   14994:      	andeq	r12, r0, r0, lsl r10
   14998:      	andeq	r12, r0, r8, asr #15
   1499c:      	andeq	r12, r0, r0, ror r10
   149a0:      	andeq	r12, r0, r12, ror #19
   149a4:      	andeq	r12, r0, r4, lsr #15
   149a8:      	andeq	r12, r0, r4, ror #19
   149ac:      	andeq	r12, r0, r8, asr #19
   149b0:      	andeq	r12, r0, r0, lsl #15
   149b4:      	andeq	r12, r0, r12, lsl #20
   149b8:      	andeq	r12, r0, r4, lsr #19
   149bc:      	andeq	r12, r0, r12, asr r7
   149c0:      	andeq	r12, r0, r0, asr #19
   149c4:      	andeq	r12, r0, r0, lsl #19

000149c8 <wlxs_buffer_load>:
   149c8:      	ldr	r12, [r0, #0x10]
   149cc:      	str	lr, [sp, #-0x4]!
   149d0:      	cmp	r12, #0
   149d4:      	sub	sp, sp, #28
   149d8:      	beq	0x14a28 <wlxs_buffer_load+0x60> @ imm = #0x48
   149dc:      	ldr	lr, [r12, #0x24]
   149e0:      	cmp	lr, #0
   149e4:      	beq	0x14a70 <wlxs_buffer_load+0xa8> @ imm = #0x84
   149e8:      	ldr	r12, [lr, #0x20]
   149ec:      	cmp	r12, #0
   149f0:      	beq	0x14a4c <wlxs_buffer_load+0x84> @ imm = #0x54
   149f4:      	ldr	lr, [sp, #0x20]
   149f8:      	str	lr, [sp]
   149fc:      	ldr	lr, [sp, #0x24]
   14a00:      	str	lr, [sp, #0x4]
   14a04:      	ldr	lr, [sp, #0x28]
   14a08:      	str	lr, [sp, #0x8]
   14a0c:      	ldr	lr, [sp, #0x2c]
   14a10:      	str	lr, [sp, #0xc]
   14a14:      	ldr	lr, [sp, #0x30]
   14a18:      	str	lr, [sp, #0x10]
   14a1c:      	blx	r12
   14a20:      	add	sp, sp, #28
   14a24:      	ldr	pc, [sp], #4
   14a28:      	ldr	r0, [pc, #0x64]         @ 0x14a94 <wlxs_buffer_load+0xcc>
   14a2c:      	movw	r2, #0x10a
   14a30:      	ldr	lr, [pc, #0x60]         @ 0x14a98 <wlxs_buffer_load+0xd0>
   14a34:      	ldr	r1, [pc, #0x60]         @ 0x14a9c <wlxs_buffer_load+0xd4>
   14a38:      	add	r12, pc, r0
   14a3c:      	add	r3, r12, #224
   14a40:      	add	r0, pc, lr
   14a44:      	add	r1, pc, r1
   14a48:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x8388
   14a4c:      	ldr	r3, [pc, #0x4c]         @ 0x14aa0 <wlxs_buffer_load+0xd8>
   14a50:      	mov	r2, #268
   14a54:      	ldr	r0, [pc, #0x48]         @ 0x14aa4 <wlxs_buffer_load+0xdc>
   14a58:      	ldr	r12, [pc, #0x48]        @ 0x14aa8 <wlxs_buffer_load+0xe0>
   14a5c:      	add	r1, pc, r3
   14a60:      	add	r3, r1, #224
   14a64:      	add	r0, pc, r0
   14a68:      	add	r1, pc, r12
   14a6c:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x83ac
   14a70:      	ldr	r2, [pc, #0x34]         @ 0x14aac <wlxs_buffer_load+0xe4>
   14a74:      	ldr	r3, [pc, #0x34]         @ 0x14ab0 <wlxs_buffer_load+0xe8>
   14a78:      	ldr	r1, [pc, #0x34]         @ 0x14ab4 <wlxs_buffer_load+0xec>
   14a7c:      	add	lr, pc, r2
   14a80:      	add	r0, pc, r3
   14a84:      	movw	r2, #0x10b
   14a88:      	add	r3, lr, #224
   14a8c:      	add	r1, pc, r1
   14a90:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x83d0
   14a94:      	muleq	r0, r0, r6
   14a98:      	andeq	r12, r0, r12, asr r9
   14a9c:      	strheq	r12, [r0], -r4
   14aa0:      	andeq	r12, r0, r12, ror #12
   14aa4:      	andeq	r12, r0, r8, ror #18
   14aa8:      	muleq	r0, r0, r8
   14aac:      	andeq	r12, r0, r12, asr #12
   14ab0:      	andeq	r12, r0, r12, lsr #18
   14ab4:      	andeq	r12, r0, r12, ror #16

00014ab8 <wlxs_buffer_free>:
   14ab8:      	push	{r3, lr}
   14abc:      	ldr	r3, [r0, #0x10]
   14ac0:      	cmp	r3, #0
   14ac4:      	beq	0x14ae8 <wlxs_buffer_free+0x30> @ imm = #0x1c
   14ac8:      	ldr	r1, [r3, #0x24]
   14acc:      	cmp	r1, #0
   14ad0:      	beq	0x14b30 <wlxs_buffer_free+0x78> @ imm = #0x58
   14ad4:      	ldr	r2, [r1, #0x24]
   14ad8:      	cmp	r2, #0
   14adc:      	beq	0x14b0c <wlxs_buffer_free+0x54> @ imm = #0x28
   14ae0:      	blx	r2
   14ae4:      	pop	{r3, pc}
   14ae8:      	ldr	r2, [pc, #0x64]         @ 0x14b54 <wlxs_buffer_free+0x9c>
   14aec:      	ldr	r3, [pc, #0x64]         @ 0x14b58 <wlxs_buffer_free+0xa0>
   14af0:      	ldr	r12, [pc, #0x64]        @ 0x14b5c <wlxs_buffer_free+0xa4>
   14af4:      	add	r1, pc, r2
   14af8:      	add	r0, pc, r3
   14afc:      	movw	r2, #0x113
   14b00:      	add	r3, r1, #244
   14b04:      	add	r1, pc, r12
   14b08:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x8448
   14b0c:      	ldr	r0, [pc, #0x4c]         @ 0x14b60 <wlxs_buffer_free+0xa8>
   14b10:      	movw	r2, #0x115
   14b14:      	ldr	lr, [pc, #0x48]         @ 0x14b64 <wlxs_buffer_free+0xac>
   14b18:      	ldr	r1, [pc, #0x48]         @ 0x14b68 <wlxs_buffer_free+0xb0>
   14b1c:      	add	r12, pc, r0
   14b20:      	add	r3, r12, #244
   14b24:      	add	r0, pc, lr
   14b28:      	add	r1, pc, r1
   14b2c:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x846c
   14b30:      	ldr	r3, [pc, #0x34]         @ 0x14b6c <wlxs_buffer_free+0xb4>
   14b34:      	mov	r2, #276
   14b38:      	ldr	r0, [pc, #0x30]         @ 0x14b70 <wlxs_buffer_free+0xb8>
   14b3c:      	ldr	lr, [pc, #0x30]         @ 0x14b74 <wlxs_buffer_free+0xbc>
   14b40:      	add	r12, pc, r3
   14b44:      	add	r0, pc, r0
   14b48:      	add	r3, r12, #244
   14b4c:      	add	r1, pc, lr
   14b50:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x8490
   14b54:      	ldrdeq	r12, sp, [r0], -r4
   14b58:      	andeq	r12, r0, r4, lsr #17
   14b5c:      	strdeq	r12, sp, [r0], -r4
   14b60:      	andeq	r12, r0, r12, lsr #11
   14b64:      	ldrdeq	r12, sp, [r0], -r4
   14b68:      	ldrdeq	r12, sp, [r0], -r0
   14b6c:      	andeq	r12, r0, r8, lsl #11
   14b70:      	andeq	r12, r0, r8, ror #16
   14b74:      	andeq	r12, r0, r12, lsr #15
   14b78:      	push	{r3, lr}
   14b7c:      	subs	r3, r0, #0
   14b80:      	beq	0x14ba0 <wlxs_buffer_free+0xe8> @ imm = #0x18
   14b84:      	ldr	r2, [r3, #0x14]
   14b88:      	cmp	r2, #0
   14b8c:      	movne	r2, #0
   14b90:      	strne	r2, [r3, #0xc]
   14b94:      	popne	{r3, pc}
   14b98:      	pop	{r3, lr}
   14b9c:      	b	0x14ab8 <wlxs_buffer_free> @ imm = #-0xec
   14ba0:      	ldr	r0, [pc, #0x10]         @ 0x14bb8 <wlxs_buffer_free+0x100>
   14ba4:      	mov	r2, #41
   14ba8:      	ldr	r1, [pc, #0xc]          @ 0x14bbc <wlxs_buffer_free+0x104>
   14bac:      	add	r0, pc, r0
   14bb0:      	add	r1, pc, r1
   14bb4:      	bl	0x1ea54 <npe_abort>     @ imm = #0x9e98
   14bb8:      	andeq	r10, r0, r8, lsl #27
   14bbc:      	andeq	r12, r0, r8, asr #14

00014bc0 <wlxs_buffer_unref>:
   14bc0:      	ldr	r1, [r0, #0x14]
   14bc4:      	push	{r3, lr}
   14bc8:      	cmp	r1, #0
   14bcc:      	ble	0x14c00 <wlxs_buffer_unref+0x40> @ imm = #0x2c
   14bd0:      	sub	r1, r1, #1
   14bd4:      	str	r1, [r0, #0x14]
   14bd8:      	cmp	r1, #0
   14bdc:      	popne	{r3, pc}
   14be0:      	ldr	r2, [r0, #0xc]
   14be4:      	cmp	r2, #0
   14be8:      	beq	0x14bf8 <wlxs_buffer_unref+0x38> @ imm = #0x8
   14bec:      	mov	r0, r2
   14bf0:      	pop	{r3, lr}
   14bf4:      	b	0xca40 <wl_resource_post_event@plt> @ imm = #-0x81bc
   14bf8:      	pop	{r3, lr}
   14bfc:      	b	0x14ab8 <wlxs_buffer_free> @ imm = #-0x14c
   14c00:      	ldr	r0, [pc, #0x1c]         @ 0x14c24 <wlxs_buffer_unref+0x64>
   14c04:      	mov	r2, #75
   14c08:      	ldr	lr, [pc, #0x18]         @ 0x14c28 <wlxs_buffer_unref+0x68>
   14c0c:      	ldr	r1, [pc, #0x18]         @ 0x14c2c <wlxs_buffer_unref+0x6c>
   14c10:      	add	r12, pc, r0
   14c14:      	add	r3, r12, #264
   14c18:      	add	r0, pc, lr
   14c1c:      	add	r1, pc, r1
   14c20:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x8560
   14c24:      	strheq	r12, [r0], -r8
   14c28:      	andeq	r12, r0, r12, lsl #16
   14c2c:      	ldrdeq	r12, sp, [r0], -r12

00014c30 <wlxs_buffer_width>:
   14c30:      	push	{r3, lr}
   14c34:      	ldr	r3, [r0, #0x10]
   14c38:      	cmp	r3, #0
   14c3c:      	beq	0x14c60 <wlxs_buffer_width+0x30> @ imm = #0x1c
   14c40:      	ldr	r1, [r3, #0x24]
   14c44:      	cmp	r1, #0
   14c48:      	beq	0x14ca8 <wlxs_buffer_width+0x78> @ imm = #0x58
   14c4c:      	ldr	r2, [r1, #0x28]
   14c50:      	cmp	r2, #0
   14c54:      	beq	0x14c84 <wlxs_buffer_width+0x54> @ imm = #0x28
   14c58:      	blx	r2
   14c5c:      	pop	{r3, pc}
   14c60:      	ldr	r2, [pc, #0x64]         @ 0x14ccc <wlxs_buffer_width+0x9c>
   14c64:      	ldr	r3, [pc, #0x64]         @ 0x14cd0 <wlxs_buffer_width+0xa0>
   14c68:      	ldr	r12, [pc, #0x64]        @ 0x14cd4 <wlxs_buffer_width+0xa4>
   14c6c:      	add	r1, pc, r2
   14c70:      	add	r0, pc, r3
   14c74:      	mov	r2, #284
   14c78:      	add	r3, r1, r2
   14c7c:      	add	r1, pc, r12
   14c80:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x85c0
   14c84:      	ldr	r0, [pc, #0x4c]         @ 0x14cd8 <wlxs_buffer_width+0xa8>
   14c88:      	movw	r2, #0x11e
   14c8c:      	ldr	lr, [pc, #0x48]         @ 0x14cdc <wlxs_buffer_width+0xac>
   14c90:      	ldr	r1, [pc, #0x48]         @ 0x14ce0 <wlxs_buffer_width+0xb0>
   14c94:      	add	r12, pc, r0
   14c98:      	add	r3, r12, #284
   14c9c:      	add	r0, pc, lr
   14ca0:      	add	r1, pc, r1
   14ca4:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x85e4
   14ca8:      	ldr	r3, [pc, #0x34]         @ 0x14ce4 <wlxs_buffer_width+0xb4>
   14cac:      	movw	r2, #0x11d
   14cb0:      	ldr	r0, [pc, #0x30]         @ 0x14ce8 <wlxs_buffer_width+0xb8>
   14cb4:      	ldr	lr, [pc, #0x30]         @ 0x14cec <wlxs_buffer_width+0xbc>
   14cb8:      	add	r12, pc, r3
   14cbc:      	add	r0, pc, r0
   14cc0:      	add	r3, r12, #284
   14cc4:      	add	r1, pc, lr
   14cc8:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x8608
   14ccc:      	andeq	r12, r0, r12, asr r4
   14cd0:      	andeq	r12, r0, r12, lsr #14
   14cd4:      	andeq	r12, r0, r12, ror r6
   14cd8:      	andeq	r12, r0, r4, lsr r4
   14cdc:      	andeq	r12, r0, r0, lsr #15
   14ce0:      	andeq	r12, r0, r8, asr r6
   14ce4:      	andeq	r12, r0, r0, lsl r4
   14ce8:      	strdeq	r12, sp, [r0], -r0
   14cec:      	andeq	r12, r0, r4, lsr r6

00014cf0 <wlxs_buffer_height>:
   14cf0:      	push	{r3, lr}
   14cf4:      	ldr	r3, [r0, #0x10]
   14cf8:      	cmp	r3, #0
   14cfc:      	beq	0x14d20 <wlxs_buffer_height+0x30> @ imm = #0x1c
   14d00:      	ldr	r1, [r3, #0x24]
   14d04:      	cmp	r1, #0
   14d08:      	beq	0x14d68 <wlxs_buffer_height+0x78> @ imm = #0x58
   14d0c:      	ldr	r2, [r1, #0x2c]
   14d10:      	cmp	r2, #0
   14d14:      	beq	0x14d44 <wlxs_buffer_height+0x54> @ imm = #0x28
   14d18:      	blx	r2
   14d1c:      	pop	{r3, pc}
   14d20:      	ldr	r2, [pc, #0x64]         @ 0x14d8c <wlxs_buffer_height+0x9c>
   14d24:      	ldr	r3, [pc, #0x64]         @ 0x14d90 <wlxs_buffer_height+0xa0>
   14d28:      	ldr	r12, [pc, #0x64]        @ 0x14d94 <wlxs_buffer_height+0xa4>
   14d2c:      	add	r1, pc, r2
   14d30:      	add	r0, pc, r3
   14d34:      	movw	r2, #0x125
   14d38:      	add	r3, r1, #304
   14d3c:      	add	r1, pc, r12
   14d40:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x8680
   14d44:      	ldr	r0, [pc, #0x4c]         @ 0x14d98 <wlxs_buffer_height+0xa8>
   14d48:      	movw	r2, #0x127
   14d4c:      	ldr	lr, [pc, #0x48]         @ 0x14d9c <wlxs_buffer_height+0xac>
   14d50:      	ldr	r1, [pc, #0x48]         @ 0x14da0 <wlxs_buffer_height+0xb0>
   14d54:      	add	r12, pc, r0
   14d58:      	add	r3, r12, #304
   14d5c:      	add	r0, pc, lr
   14d60:      	add	r1, pc, r1
   14d64:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x86a4
   14d68:      	ldr	r3, [pc, #0x34]         @ 0x14da4 <wlxs_buffer_height+0xb4>
   14d6c:      	movw	r2, #0x126
   14d70:      	ldr	r0, [pc, #0x30]         @ 0x14da8 <wlxs_buffer_height+0xb8>
   14d74:      	ldr	lr, [pc, #0x30]         @ 0x14dac <wlxs_buffer_height+0xbc>
   14d78:      	add	r12, pc, r3
   14d7c:      	add	r0, pc, r0
   14d80:      	add	r3, r12, #304
   14d84:      	add	r1, pc, lr
   14d88:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x86c8
   14d8c:      	muleq	r0, r12, r3
   14d90:      	andeq	r12, r0, r12, ror #12
   14d94:      	strheq	r12, [r0], -r12
   14d98:      	andeq	r12, r0, r4, ror r3
   14d9c:      	andeq	r12, r0, r0, lsl r7
   14da0:      	muleq	r0, r8, r5
   14da4:      	andeq	r12, r0, r0, asr r3
   14da8:      	andeq	r12, r0, r0, lsr r6
   14dac:      	andeq	r12, r0, r4, ror r5

00014db0 <wlxs_buffer_get_pixel>:
   14db0:      	push	{r3, lr}
   14db4:      	ldr	r3, [r0, #0x10]
   14db8:      	cmp	r3, #0
   14dbc:      	beq	0x14de0 <wlxs_buffer_get_pixel+0x30> @ imm = #0x1c
   14dc0:      	ldr	r12, [r3, #0x24]
   14dc4:      	cmp	r12, #0
   14dc8:      	beq	0x14e28 <wlxs_buffer_get_pixel+0x78> @ imm = #0x58
   14dcc:      	ldr	r3, [r12, #0x30]
   14dd0:      	cmp	r3, #0
   14dd4:      	beq	0x14e04 <wlxs_buffer_get_pixel+0x54> @ imm = #0x28
   14dd8:      	blx	r3
   14ddc:      	pop	{r3, pc}
   14de0:      	ldr	lr, [pc, #0x64]         @ 0x14e4c <wlxs_buffer_get_pixel+0x9c>
   14de4:      	movw	r2, #0x12e
   14de8:      	ldr	r3, [pc, #0x60]         @ 0x14e50 <wlxs_buffer_get_pixel+0xa0>
   14dec:      	ldr	r1, [pc, #0x60]         @ 0x14e54 <wlxs_buffer_get_pixel+0xa4>
   14df0:      	add	r12, pc, lr
   14df4:      	add	r0, pc, r3
   14df8:      	add	r3, r12, #324
   14dfc:      	add	r1, pc, r1
   14e00:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x8740
   14e04:      	ldr	r0, [pc, #0x4c]         @ 0x14e58 <wlxs_buffer_get_pixel+0xa8>
   14e08:      	mov	r2, #304
   14e0c:      	ldr	lr, [pc, #0x48]         @ 0x14e5c <wlxs_buffer_get_pixel+0xac>
   14e10:      	ldr	r12, [pc, #0x48]        @ 0x14e60 <wlxs_buffer_get_pixel+0xb0>
   14e14:      	add	r1, pc, r0
   14e18:      	add	r3, r1, #324
   14e1c:      	add	r0, pc, lr
   14e20:      	add	r1, pc, r12
   14e24:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x8764
   14e28:      	ldr	r2, [pc, #0x34]         @ 0x14e64 <wlxs_buffer_get_pixel+0xb4>
   14e2c:      	ldr	r0, [pc, #0x34]         @ 0x14e68 <wlxs_buffer_get_pixel+0xb8>
   14e30:      	ldr	r1, [pc, #0x34]         @ 0x14e6c <wlxs_buffer_get_pixel+0xbc>
   14e34:      	add	r3, pc, r2
   14e38:      	add	r0, pc, r0
   14e3c:      	movw	r2, #0x12f
   14e40:      	add	r3, r3, #324
   14e44:      	add	r1, pc, r1
   14e48:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x8788
   14e4c:      	ldrdeq	r12, sp, [r0], -r8
   14e50:      	andeq	r12, r0, r8, lsr #11
   14e54:      	strdeq	r12, sp, [r0], -r12
   14e58:      	strheq	r12, [r0], -r4
   14e5c:      	andeq	r12, r0, r0, lsl #13
   14e60:      	ldrdeq	r12, sp, [r0], -r8
   14e64:      	muleq	r0, r4, r2
   14e68:      	andeq	r12, r0, r4, ror r5
   14e6c:      	strheq	r12, [r0], -r4

00014e70 <wlxs_buffer_has_alpha>:
   14e70:      	push	{r3, lr}
   14e74:      	ldr	r3, [r0, #0x10]
   14e78:      	cmp	r3, #0
   14e7c:      	beq	0x14ea0 <wlxs_buffer_has_alpha+0x30> @ imm = #0x1c
   14e80:      	ldr	r1, [r3, #0x24]
   14e84:      	cmp	r1, #0
   14e88:      	beq	0x14ee8 <wlxs_buffer_has_alpha+0x78> @ imm = #0x58
   14e8c:      	ldr	r2, [r1, #0x34]
   14e90:      	cmp	r2, #0
   14e94:      	beq	0x14ec4 <wlxs_buffer_has_alpha+0x54> @ imm = #0x28
   14e98:      	blx	r2
   14e9c:      	pop	{r3, pc}
   14ea0:      	ldr	r2, [pc, #0x64]         @ 0x14f0c <wlxs_buffer_has_alpha+0x9c>
   14ea4:      	ldr	r3, [pc, #0x64]         @ 0x14f10 <wlxs_buffer_has_alpha+0xa0>
   14ea8:      	ldr	r12, [pc, #0x64]        @ 0x14f14 <wlxs_buffer_has_alpha+0xa4>
   14eac:      	add	r1, pc, r2
   14eb0:      	add	r0, pc, r3
   14eb4:      	movw	r2, #0x137
   14eb8:      	add	r3, r1, #348
   14ebc:      	add	r1, pc, r12
   14ec0:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x8800
   14ec4:      	ldr	r0, [pc, #0x4c]         @ 0x14f18 <wlxs_buffer_has_alpha+0xa8>
   14ec8:      	movw	r2, #0x139
   14ecc:      	ldr	lr, [pc, #0x48]         @ 0x14f1c <wlxs_buffer_has_alpha+0xac>
   14ed0:      	ldr	r1, [pc, #0x48]         @ 0x14f20 <wlxs_buffer_has_alpha+0xb0>
   14ed4:      	add	r12, pc, r0
   14ed8:      	add	r3, r12, #348
   14edc:      	add	r0, pc, lr
   14ee0:      	add	r1, pc, r1
   14ee4:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x8824
   14ee8:      	ldr	r3, [pc, #0x34]         @ 0x14f24 <wlxs_buffer_has_alpha+0xb4>
   14eec:      	mov	r2, #312
   14ef0:      	ldr	r0, [pc, #0x30]         @ 0x14f28 <wlxs_buffer_has_alpha+0xb8>
   14ef4:      	ldr	lr, [pc, #0x30]         @ 0x14f2c <wlxs_buffer_has_alpha+0xbc>
   14ef8:      	add	r12, pc, r3
   14efc:      	add	r0, pc, r0
   14f00:      	add	r3, r12, #348
   14f04:      	add	r1, pc, lr
   14f08:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x8848
   14f0c:      	andeq	r12, r0, r12, lsl r2
   14f10:      	andeq	r12, r0, r12, ror #9
   14f14:      	andeq	r12, r0, r12, lsr r4
   14f18:      	strdeq	r12, sp, [r0], -r4
   14f1c:      	strdeq	r12, sp, [r0], -r4
   14f20:      	andeq	r12, r0, r8, lsl r4
   14f24:      	ldrdeq	r12, sp, [r0], -r0
   14f28:      	strheq	r12, [r0], -r0
   14f2c:      	strdeq	r12, sp, [r0], -r4

00014f30 <wlxs_buffer_read_pixels>:
   14f30:      	ldr	r12, [r0, #0x10]
   14f34:      	str	lr, [sp, #-0x4]!
   14f38:      	cmp	r12, #0
   14f3c:      	sub	sp, sp, #20
   14f40:      	beq	0x14f80 <wlxs_buffer_read_pixels+0x50> @ imm = #0x38
   14f44:      	ldr	lr, [r12, #0x24]
   14f48:      	cmp	lr, #0
   14f4c:      	beq	0x14fc8 <wlxs_buffer_read_pixels+0x98> @ imm = #0x74
   14f50:      	ldr	r12, [lr, #0x38]
   14f54:      	cmp	r12, #0
   14f58:      	beq	0x14fa4 <wlxs_buffer_read_pixels+0x74> @ imm = #0x44
   14f5c:      	ldr	lr, [sp, #0x18]
   14f60:      	str	lr, [sp]
   14f64:      	ldr	lr, [sp, #0x1c]
   14f68:      	str	lr, [sp, #0x4]
   14f6c:      	ldr	lr, [sp, #0x20]
   14f70:      	str	lr, [sp, #0x8]
   14f74:      	blx	r12
   14f78:      	add	sp, sp, #20
   14f7c:      	ldr	pc, [sp], #4
   14f80:      	ldr	r0, [pc, #0x64]         @ 0x14fec <wlxs_buffer_read_pixels+0xbc>
   14f84:      	mov	r2, #320
   14f88:      	ldr	lr, [pc, #0x60]         @ 0x14ff0 <wlxs_buffer_read_pixels+0xc0>
   14f8c:      	ldr	r1, [pc, #0x60]         @ 0x14ff4 <wlxs_buffer_read_pixels+0xc4>
   14f90:      	add	r12, pc, r0
   14f94:      	add	r3, r12, #372
   14f98:      	add	r0, pc, lr
   14f9c:      	add	r1, pc, r1
   14fa0:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x88e0
   14fa4:      	ldr	r3, [pc, #0x4c]         @ 0x14ff8 <wlxs_buffer_read_pixels+0xc8>
   14fa8:      	movw	r2, #0x142
   14fac:      	ldr	r0, [pc, #0x48]         @ 0x14ffc <wlxs_buffer_read_pixels+0xcc>
   14fb0:      	ldr	r12, [pc, #0x48]        @ 0x15000 <wlxs_buffer_read_pixels+0xd0>
   14fb4:      	add	r1, pc, r3
   14fb8:      	add	r3, r1, #372
   14fbc:      	add	r0, pc, r0
   14fc0:      	add	r1, pc, r12
   14fc4:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x8904
   14fc8:      	ldr	r2, [pc, #0x34]         @ 0x15004 <wlxs_buffer_read_pixels+0xd4>
   14fcc:      	ldr	r3, [pc, #0x34]         @ 0x15008 <wlxs_buffer_read_pixels+0xd8>
   14fd0:      	ldr	r1, [pc, #0x34]         @ 0x1500c <wlxs_buffer_read_pixels+0xdc>
   14fd4:      	add	lr, pc, r2
   14fd8:      	add	r0, pc, r3
   14fdc:      	movw	r2, #0x141
   14fe0:      	add	r3, lr, #372
   14fe4:      	add	r1, pc, r1
   14fe8:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x8928
   14fec:      	andeq	r12, r0, r8, lsr r1
   14ff0:      	andeq	r12, r0, r4, lsl #8
   14ff4:      	andeq	r12, r0, r12, asr r3
   14ff8:      	andeq	r12, r0, r4, lsl r1
   14ffc:      	andeq	r12, r0, r8, asr #10
   15000:      	andeq	r12, r0, r8, lsr r3
   15004:      	strdeq	r12, sp, [r0], -r4
   15008:      	ldrdeq	r12, sp, [r0], -r4
   1500c:      	andeq	r12, r0, r4, lsl r3
   15010:      	subs	r12, r0, #0
   15014:      	push	{r4, lr}
   15018:      	sub	sp, sp, #8
   1501c:      	beq	0x15050 <wlxs_buffer_read_pixels+0x120> @ imm = #0x2c
   15020:      	ldr	r4, [r12, #0x24]
   15024:      	cmp	r4, #0
   15028:      	beq	0x15074 <wlxs_buffer_read_pixels+0x144> @ imm = #0x44
   1502c:      	ldr	r12, [r4, #0x3c]
   15030:      	cmp	r12, #0
   15034:      	moveq	r0, r12
   15038:      	beq	0x15048 <wlxs_buffer_read_pixels+0x118> @ imm = #0x8
   1503c:      	ldr	lr, [sp, #0x10]
   15040:      	str	lr, [sp]
   15044:      	blx	r12
   15048:      	add	sp, sp, #8
   1504c:      	pop	{r4, pc}
   15050:      	ldr	r2, [pc, #0x40]         @ 0x15098 <wlxs_buffer_read_pixels+0x168>
   15054:      	ldr	lr, [pc, #0x40]         @ 0x1509c <wlxs_buffer_read_pixels+0x16c>
   15058:      	ldr	r1, [pc, #0x40]         @ 0x150a0 <wlxs_buffer_read_pixels+0x170>
   1505c:      	add	r12, pc, r2
   15060:      	add	r0, pc, lr
   15064:      	mov	r2, #328
   15068:      	add	r3, r12, #396
   1506c:      	add	r1, pc, r1
   15070:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x89b0
   15074:      	ldr	r3, [pc, #0x28]         @ 0x150a4 <wlxs_buffer_read_pixels+0x174>
   15078:      	movw	r2, #0x149
   1507c:      	ldr	r0, [pc, #0x24]         @ 0x150a8 <wlxs_buffer_read_pixels+0x178>
   15080:      	ldr	r4, [pc, #0x24]         @ 0x150ac <wlxs_buffer_read_pixels+0x17c>
   15084:      	add	r1, pc, r3
   15088:      	add	r3, r1, #396
   1508c:      	add	r0, pc, r0
   15090:      	add	r1, pc, r4
   15094:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x89d4
   15098:      	andeq	r12, r0, r12, rrx
   1509c:      	andeq	r12, r0, r4, asr #6
   150a0:      	andeq	r12, r0, r12, lsl #5
   150a4:      	andeq	r12, r0, r4, asr #32
   150a8:      	andeq	r12, r0, r8, lsr #6
   150ac:      	andeq	r12, r0, r8, ror #4
   150b0:      	push	{r3, lr}
   150b4:      	subs	r3, r0, #0
   150b8:      	beq	0x15108 <wlxs_buffer_read_pixels+0x1d8> @ imm = #0x48
   150bc:      	ldr	r12, [r3, #0x24]
   150c0:      	cmp	r12, #0
   150c4:      	beq	0x150e4 <wlxs_buffer_read_pixels+0x1b4> @ imm = #0x18
   150c8:      	ldr	r3, [r12, #0x40]
   150cc:      	cmp	r3, #0
   150d0:      	beq	0x150dc <wlxs_buffer_read_pixels+0x1ac> @ imm = #0x4
   150d4:      	blx	r3
   150d8:      	pop	{r3, pc}
   150dc:      	mov	r0, r3
   150e0:      	pop	{r3, pc}
   150e4:      	ldr	r0, [pc, #0x40]         @ 0x1512c <wlxs_buffer_read_pixels+0x1fc>
   150e8:      	movw	r2, #0x152
   150ec:      	ldr	lr, [pc, #0x3c]         @ 0x15130 <wlxs_buffer_read_pixels+0x200>
   150f0:      	ldr	r12, [pc, #0x3c]        @ 0x15134 <wlxs_buffer_read_pixels+0x204>
   150f4:      	add	r1, pc, r0
   150f8:      	add	r3, r1, #424
   150fc:      	add	r0, pc, lr
   15100:      	add	r1, pc, r12
   15104:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x8a44
   15108:      	ldr	r2, [pc, #0x28]         @ 0x15138 <wlxs_buffer_read_pixels+0x208>
   1510c:      	ldr	r0, [pc, #0x28]         @ 0x1513c <wlxs_buffer_read_pixels+0x20c>
   15110:      	ldr	r1, [pc, #0x28]         @ 0x15140 <wlxs_buffer_read_pixels+0x210>
   15114:      	add	r3, pc, r2
   15118:      	add	r0, pc, r0
   1511c:      	movw	r2, #0x151
   15120:      	add	r3, r3, #424
   15124:      	add	r1, pc, r1
   15128:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x8a68
   1512c:      	ldrdeq	r11, r12, [r0], -r4
   15130:      	strheq	r12, [r0], -r8
   15134:      	strdeq	r12, sp, [r0], -r8
   15138:      	strheq	r11, [r0], -r4
   1513c:      	andeq	r12, r0, r12, lsl #5
   15140:      	ldrdeq	r12, sp, [r0], -r4
   15144:      	push	{r3, lr}
   15148:      	subs	r3, r0, #0
   1514c:      	beq	0x15170 <wlxs_buffer_read_pixels+0x240> @ imm = #0x1c
   15150:      	ldr	r1, [r3, #0x24]
   15154:      	cmp	r1, #0
   15158:      	beq	0x15194 <wlxs_buffer_read_pixels+0x264> @ imm = #0x34
   1515c:      	ldr	r2, [r1, #0x44]
   15160:      	cmp	r2, #0
   15164:      	popeq	{r3, pc}
   15168:      	blx	r2
   1516c:      	pop	{r3, pc}
   15170:      	ldr	r3, [pc, #0x40]         @ 0x151b8 <wlxs_buffer_read_pixels+0x288>
   15174:      	movw	r2, #0x15a
   15178:      	ldr	r0, [pc, #0x3c]         @ 0x151bc <wlxs_buffer_read_pixels+0x28c>
   1517c:      	ldr	lr, [pc, #0x3c]         @ 0x151c0 <wlxs_buffer_read_pixels+0x290>
   15180:      	add	r12, pc, r3
   15184:      	add	r0, pc, r0
   15188:      	add	r3, r12, #452
   1518c:      	add	r1, pc, lr
   15190:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x8ad0
   15194:      	ldr	r0, [pc, #0x28]         @ 0x151c4 <wlxs_buffer_read_pixels+0x294>
   15198:      	movw	r2, #0x15b
   1519c:      	ldr	lr, [pc, #0x24]         @ 0x151c8 <wlxs_buffer_read_pixels+0x298>
   151a0:      	ldr	r1, [pc, #0x24]         @ 0x151cc <wlxs_buffer_read_pixels+0x29c>
   151a4:      	add	r12, pc, r0
   151a8:      	add	r3, r12, #452
   151ac:      	add	r0, pc, lr
   151b0:      	add	r1, pc, r1
   151b4:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x8af4
   151b8:      	andeq	r11, r0, r8, asr #30
   151bc:      	andeq	r12, r0, r0, lsr #4
   151c0:      	andeq	r12, r0, r12, ror #2
   151c4:      	andeq	r11, r0, r4, lsr #30
   151c8:      	andeq	r12, r0, r8, lsl #4
   151cc:      	andeq	r12, r0, r8, asr #2

000151d0 <wlxs_output_screenshot>:
   151d0:      	push	{r4, r5, r6, r7, r8, r9, lr}
   151d4:      	subs	r5, r0, #0
   151d8:      	sub	sp, sp, #20
   151dc:      	beq	0x15298 <wlxs_output_screenshot+0xc8> @ imm = #0xb4
   151e0:      	ldr	r3, [r5, #0x24]
   151e4:      	cmp	r3, #0
   151e8:      	beq	0x152bc <wlxs_output_screenshot+0xec> @ imm = #0xcc
   151ec:      	ldr	r4, [r3, #0x48]
   151f0:      	cmp	r4, #0
   151f4:      	beq	0x15204 <wlxs_output_screenshot+0x34> @ imm = #0x8
   151f8:      	blx	r4
   151fc:      	add	sp, sp, #20
   15200:      	pop	{r4, r5, r6, r7, r8, r9, pc}
   15204:      	ldr	r0, [r3, #0x4c]
   15208:      	cmp	r0, #0
   1520c:      	beq	0x15278 <wlxs_output_screenshot+0xa8> @ imm = #0x64
   15210:      	mov	r0, r1
   15214:      	bl	0xc6b0 <wl_shm_buffer_get@plt> @ imm = #-0x8b6c
   15218:      	subs	r6, r0, #0
   1521c:      	beq	0x1528c <wlxs_output_screenshot+0xbc> @ imm = #0x68
   15220:      	bl	0xc4c4 <wl_shm_buffer_get_width@plt> @ imm = #-0x8d64
   15224:      	mov	r9, r0
   15228:      	mov	r0, r6
   1522c:      	bl	0xc83c <wl_shm_buffer_get_height@plt> @ imm = #-0x89f8
   15230:      	mov	r8, r0
   15234:      	mov	r0, r6
   15238:      	bl	0xcb18 <wl_shm_buffer_get_stride@plt> @ imm = #-0x8728
   1523c:      	mov	r7, r0
   15240:      	mov	r0, r6
   15244:      	bl	0xc4dc <wl_shm_buffer_get_data@plt> @ imm = #-0x8d70
   15248:      	ldr	r12, [r5, #0x24]
   1524c:      	mov	r1, r4
   15250:      	str	r8, [sp]
   15254:      	str	r7, [sp, #0x4]
   15258:      	mov	r3, r9
   1525c:      	mov	r2, r4
   15260:      	str	r0, [sp, #0x8]
   15264:      	mov	r0, r5
   15268:      	ldr	r5, [r12, #0x4c]
   1526c:      	blx	r5
   15270:      	add	sp, sp, #20
   15274:      	pop	{r4, r5, r6, r7, r8, r9, pc}
   15278:      	ldr	r1, [pc, #0x60]         @ 0x152e0 <wlxs_output_screenshot+0x110>
   1527c:      	add	r1, pc, r1
   15280:      	add	sp, sp, #20
   15284:      	pop	{r4, r5, r6, r7, r8, r9, lr}
   15288:      	b	0x1e8a0 <wlxs_log>      @ imm = #0x9610
   1528c:      	ldr	r7, [pc, #0x50]         @ 0x152e4 <wlxs_output_screenshot+0x114>
   15290:      	add	r1, pc, r7
   15294:      	b	0x15280 <wlxs_output_screenshot+0xb0> @ imm = #-0x1c
   15298:      	ldr	r2, [pc, #0x48]         @ 0x152e8 <wlxs_output_screenshot+0x118>
   1529c:      	ldr	r6, [pc, #0x48]         @ 0x152ec <wlxs_output_screenshot+0x11c>
   152a0:      	ldr	r9, [pc, #0x48]         @ 0x152f0 <wlxs_output_screenshot+0x120>
   152a4:      	add	r1, pc, r2
   152a8:      	add	r3, r1, #484
   152ac:      	movw	r2, #0x163
   152b0:      	add	r0, pc, r6
   152b4:      	add	r1, pc, r9
   152b8:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x8bf8
   152bc:      	ldr	r0, [pc, #0x30]         @ 0x152f4 <wlxs_output_screenshot+0x124>
   152c0:      	mov	r2, #356
   152c4:      	ldr	r3, [pc, #0x2c]         @ 0x152f8 <wlxs_output_screenshot+0x128>
   152c8:      	ldr	r4, [pc, #0x2c]         @ 0x152fc <wlxs_output_screenshot+0x12c>
   152cc:      	add	lr, pc, r0
   152d0:      	add	r0, pc, r3
   152d4:      	add	r3, lr, #484
   152d8:      	add	r1, pc, r4
   152dc:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x8c1c
   152e0:      	strdeq	r12, sp, [r0], -r4
   152e4:      	andeq	r12, r0, r8, lsr #5
   152e8:      	andeq	r11, r0, r4, lsr #28
   152ec:      	strdeq	r12, sp, [r0], -r4
   152f0:      	andeq	r12, r0, r4, asr #32
   152f4:      	strdeq	r11, r12, [r0], -r12
   152f8:      	andeq	r12, r0, r4, ror #1
   152fc:      	andeq	r12, r0, r0, lsr #32

00015300 <wlxs_output_read_pixels>:
   15300:      	push	{r4, r5, r6, lr}
   15304:      	subs	r12, r0, #0
   15308:      	sub	sp, sp, #16
   1530c:      	ldr	r6, [sp, #0x20]
   15310:      	ldr	r5, [sp, #0x24]
   15314:      	ldr	r4, [sp, #0x28]
   15318:      	beq	0x15388 <wlxs_output_read_pixels+0x88> @ imm = #0x68
   1531c:      	ldr	lr, [r12, #0x24]
   15320:      	cmp	lr, #0
   15324:      	beq	0x15364 <wlxs_output_read_pixels+0x64> @ imm = #0x38
   15328:      	ldr	r12, [lr, #0x4c]
   1532c:      	cmp	r12, #0
   15330:      	beq	0x1534c <wlxs_output_read_pixels+0x4c> @ imm = #0x14
   15334:      	str	r6, [sp]
   15338:      	str	r5, [sp, #0x4]
   1533c:      	str	r4, [sp, #0x8]
   15340:      	blx	r12
   15344:      	add	sp, sp, #16
   15348:      	pop	{r4, r5, r6, pc}
   1534c:      	ldr	r1, [pc, #0x58]         @ 0x153ac <wlxs_output_read_pixels+0xac>
   15350:      	mov	r0, r12
   15354:      	add	r1, pc, r1
   15358:      	add	sp, sp, #16
   1535c:      	pop	{r4, r5, r6, lr}
   15360:      	b	0x1e8a0 <wlxs_log>      @ imm = #0x9538
   15364:      	ldr	r3, [pc, #0x44]         @ 0x153b0 <wlxs_output_read_pixels+0xb0>
   15368:      	movw	r2, #0x187
   1536c:      	ldr	r0, [pc, #0x40]         @ 0x153b4 <wlxs_output_read_pixels+0xb4>
   15370:      	ldr	r5, [pc, #0x40]         @ 0x153b8 <wlxs_output_read_pixels+0xb8>
   15374:      	add	r6, pc, r3
   15378:      	add	r0, pc, r0
   1537c:      	add	r3, r6, #508
   15380:      	add	r1, pc, r5
   15384:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x8cc4
   15388:      	ldr	r2, [pc, #0x2c]         @ 0x153bc <wlxs_output_read_pixels+0xbc>
   1538c:      	ldr	lr, [pc, #0x2c]         @ 0x153c0 <wlxs_output_read_pixels+0xc0>
   15390:      	ldr	r12, [pc, #0x2c]        @ 0x153c4 <wlxs_output_read_pixels+0xc4>
   15394:      	add	r4, pc, r2
   15398:      	add	r0, pc, lr
   1539c:      	movw	r2, #0x186
   153a0:      	add	r3, r4, #508
   153a4:      	add	r1, pc, r12
   153a8:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x8ce8
   153ac:      	andeq	r12, r0, r12, asr #4
   153b0:      	andeq	r11, r0, r4, asr sp
   153b4:      	andeq	r12, r0, r12, lsr r0
   153b8:      	andeq	r11, r0, r8, ror pc
   153bc:      	andeq	r11, r0, r4, lsr sp
   153c0:      	andeq	r12, r0, r12
   153c4:      	andeq	r11, r0, r4, asr pc

000153c8 <wlxs_output_update_pending>:
   153c8:      	subs	r3, r0, #0
   153cc:      	push	{r4, lr}
   153d0:      	beq	0x15430 <wlxs_output_update_pending+0x68> @ imm = #0x58
   153d4:      	ldr	r1, [r3, #0x24]
   153d8:      	cmp	r1, #0
   153dc:      	beq	0x1540c <wlxs_output_update_pending+0x44> @ imm = #0x28
   153e0:      	ldr	r4, [r1, #0x50]
   153e4:      	cmp	r4, #0
   153e8:      	beq	0x153f4 <wlxs_output_update_pending+0x2c> @ imm = #0x4
   153ec:      	blx	r4
   153f0:      	pop	{r4, pc}
   153f4:      	ldr	r2, [pc, #0x58]         @ 0x15454 <wlxs_output_update_pending+0x8c>
   153f8:      	mov	r0, r4
   153fc:      	add	r1, pc, r2
   15400:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0x9498
   15404:      	mov	r0, r4
   15408:      	pop	{r4, pc}
   1540c:      	ldr	r0, [pc, #0x44]         @ 0x15458 <wlxs_output_update_pending+0x90>
   15410:      	movw	r2, #0x197
   15414:      	ldr	r12, [pc, #0x40]        @ 0x1545c <wlxs_output_update_pending+0x94>
   15418:      	ldr	lr, [pc, #0x40]         @ 0x15460 <wlxs_output_update_pending+0x98>
   1541c:      	add	r4, pc, r0
   15420:      	add	r3, r4, #532
   15424:      	add	r0, pc, r12
   15428:      	add	r1, pc, lr
   1542c:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x8d6c
   15430:      	ldr	r3, [pc, #0x2c]         @ 0x15464 <wlxs_output_update_pending+0x9c>
   15434:      	movw	r2, #0x196
   15438:      	ldr	r0, [pc, #0x28]         @ 0x15468 <wlxs_output_update_pending+0xa0>
   1543c:      	ldr	r4, [pc, #0x28]         @ 0x1546c <wlxs_output_update_pending+0xa4>
   15440:      	add	r1, pc, r3
   15444:      	add	r3, r1, #532
   15448:      	add	r0, pc, r0
   1544c:      	add	r1, pc, r4
   15450:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x8d90
   15454:      	ldrdeq	r12, sp, [r0], -r4
   15458:      	andeq	r11, r0, r12, lsr #25
   1545c:      	muleq	r0, r0, pc
   15460:      	ldrdeq	r11, r12, [r0], -r0
   15464:      	andeq	r11, r0, r8, lsl #25
   15468:      	andeq	r11, r0, r12, asr pc
   1546c:      	andeq	r11, r0, r12, lsr #29

00015470 <wlxs_output_post_frames>:
   15470:      	ldr	r2, [r0, #0x2c]
   15474:      	push	{r3, r4, r5, lr}
   15478:      	mov	r5, r0
   1547c:      	ldr	r3, [r2, #0x24]
   15480:      	cmp	r3, #0
   15484:      	beq	0x154e0 <wlxs_output_post_frames+0x70> @ imm = #0x54
   15488:      	add	r0, r2, #32
   1548c:      	sub	r4, r3, #12
   15490:      	cmp	r3, r0
   15494:      	popeq	{r3, r4, r5, pc}
   15498:      	ldr	r1, [r4]
   1549c:      	mov	r0, r5
   154a0:      	bl	0x141a8 <wlxs_get_pointer_surface+0x214> @ imm = #-0x1300
   154a4:      	ldr	r1, [r4, #0x10]
   154a8:      	cmp	r1, #0
   154ac:      	beq	0x154c8 <wlxs_output_post_frames+0x58> @ imm = #0x14
   154b0:      	ldr	r12, [r5, #0x2c]
   154b4:      	sub	r4, r1, #12
   154b8:      	add	lr, r12, #32
   154bc:      	cmp	r1, lr
   154c0:      	bne	0x15498 <wlxs_output_post_frames+0x28> @ imm = #-0x30
   154c4:      	pop	{r3, r4, r5, pc}
   154c8:      	ldr	r4, [pc, #0x28]         @ 0x154f8 <wlxs_output_post_frames+0x88>
   154cc:      	movw	r2, #0x1bb
   154d0:      	ldr	r5, [pc, #0x24]         @ 0x154fc <wlxs_output_post_frames+0x8c>
   154d4:      	add	r0, pc, r4
   154d8:      	add	r1, pc, r5
   154dc:      	bl	0x1ea54 <npe_abort>     @ imm = #0x9570
   154e0:      	ldr	r2, [pc, #0x18]         @ 0x15500 <wlxs_output_post_frames+0x90>
   154e4:      	ldr	r3, [pc, #0x18]         @ 0x15504 <wlxs_output_post_frames+0x94>
   154e8:      	add	r0, pc, r2
   154ec:      	movw	r2, #0x1bb
   154f0:      	add	r1, pc, r3
   154f4:      	bl	0x1ea54 <npe_abort>     @ imm = #0x9558
   154f8:      	andeq	r12, r0, r4, asr r1
   154fc:      	andeq	r11, r0, r0, lsr #28
   15500:      	andeq	r12, r0, r12, lsl r1
   15504:      	andeq	r11, r0, r8, lsl #28

00015508 <wlxs_output_repaint>:
   15508:      	ldr	r2, [r0, #0x2c]
   1550c:      	push	{r4, r5, r6, r7, lr}
   15510:      	mov	r6, r1
   15514:      	ldr	r3, [r2, #0x24]
   15518:      	sub	sp, sp, #28
   1551c:      	mov	r1, #0
   15520:      	mov	r5, r0
   15524:      	cmp	r3, r1
   15528:      	str	r0, [sp, #0xc]
   1552c:      	str	r6, [sp, #0x14]
   15530:      	str	r1, [sp, #0x10]
   15534:      	beq	0x15628 <wlxs_output_repaint+0x120> @ imm = #0xec
   15538:      	add	r0, r2, #32
   1553c:      	sub	r4, r3, #12
   15540:      	cmp	r3, r0
   15544:      	beq	0x15598 <wlxs_output_repaint+0x90> @ imm = #0x4c
   15548:      	add	r7, sp, #12
   1554c:      	b	0x15570 <wlxs_output_repaint+0x68> @ imm = #0x1c
   15550:      	ldr	lr, [r4, #0x10]
   15554:      	cmp	lr, #0
   15558:      	beq	0x155f8 <wlxs_output_repaint+0xf0> @ imm = #0x98
   1555c:      	ldr	r2, [r5, #0x2c]
   15560:      	sub	r4, lr, #12
   15564:      	add	r12, r2, #32
   15568:      	cmp	lr, r12
   1556c:      	beq	0x15598 <wlxs_output_repaint+0x90> @ imm = #0x24
   15570:      	add	r0, r4, #260
   15574:      	bl	0x18544 <wlxs_region_empty> @ imm = #0x2fc8
   15578:      	subs	r1, r0, #0
   1557c:      	bne	0x15550 <wlxs_output_repaint+0x48> @ imm = #-0x34
   15580:      	ldr	r3, [r4]
   15584:      	mov	r0, r7
   15588:      	mov	r2, r1
   1558c:      	str	r4, [sp, #0x10]
   15590:      	bl	0x14000 <wlxs_get_pointer_surface+0x6c> @ imm = #-0x1598
   15594:      	b	0x15550 <wlxs_output_repaint+0x48> @ imm = #-0x4c
   15598:      	ldr	r1, [r2, #0x2c]
   1559c:      	cmp	r1, #0
   155a0:      	beq	0x15640 <wlxs_output_repaint+0x138> @ imm = #0x98
   155a4:      	add	r3, r2, #40
   155a8:      	sub	r4, r1, #12
   155ac:      	cmp	r1, r3
   155b0:      	beq	0x155f0 <wlxs_output_repaint+0xe8> @ imm = #0x38
   155b4:      	ldr	r7, [r4]
   155b8:      	mov	r2, #0
   155bc:      	mov	r0, r5
   155c0:      	mov	r3, r2
   155c4:      	mov	r1, r4
   155c8:      	str	r7, [sp]
   155cc:      	blx	r6
   155d0:      	ldr	r0, [r4, #0x10]
   155d4:      	cmp	r0, #0
   155d8:      	beq	0x15610 <wlxs_output_repaint+0x108> @ imm = #0x30
   155dc:      	ldr	lr, [r5, #0x2c]
   155e0:      	sub	r4, r0, #12
   155e4:      	add	r2, lr, #40
   155e8:      	cmp	r0, r2
   155ec:      	bne	0x155b4 <wlxs_output_repaint+0xac> @ imm = #-0x40
   155f0:      	add	sp, sp, #28
   155f4:      	pop	{r4, r5, r6, r7, pc}
   155f8:      	ldr	r3, [pc, #0x58]         @ 0x15658 <wlxs_output_repaint+0x150>
   155fc:      	movw	r2, #0x1ef
   15600:      	ldr	r7, [pc, #0x54]         @ 0x1565c <wlxs_output_repaint+0x154>
   15604:      	add	r0, pc, r3
   15608:      	add	r1, pc, r7
   1560c:      	bl	0x1ea54 <npe_abort>     @ imm = #0x9440
   15610:      	ldr	r5, [pc, #0x48]         @ 0x15660 <wlxs_output_repaint+0x158>
   15614:      	mov	r2, #504
   15618:      	ldr	r6, [pc, #0x44]         @ 0x15664 <wlxs_output_repaint+0x15c>
   1561c:      	add	r0, pc, r5
   15620:      	add	r1, pc, r6
   15624:      	bl	0x1ea54 <npe_abort>     @ imm = #0x9428
   15628:      	ldr	r0, [pc, #0x38]         @ 0x15668 <wlxs_output_repaint+0x160>
   1562c:      	movw	r2, #0x1ef
   15630:      	ldr	lr, [pc, #0x34]         @ 0x1566c <wlxs_output_repaint+0x164>
   15634:      	add	r0, pc, r0
   15638:      	add	r1, pc, lr
   1563c:      	bl	0x1ea54 <npe_abort>     @ imm = #0x9410
   15640:      	ldr	r12, [pc, #0x28]        @ 0x15670 <wlxs_output_repaint+0x168>
   15644:      	mov	r2, #504
   15648:      	ldr	r1, [pc, #0x24]         @ 0x15674 <wlxs_output_repaint+0x16c>
   1564c:      	add	r0, pc, r12
   15650:      	add	r1, pc, r1
   15654:      	bl	0x1ea54 <npe_abort>     @ imm = #0x93f8
   15658:      	andeq	r11, r0, r8, lsl r4
   1565c:      	strdeq	r11, r12, [r0], -r0
   15660:      	andeq	r11, r0, r0, lsl #8
   15664:      	ldrdeq	r11, r12, [r0], -r8
   15668:      	ldrdeq	r11, r12, [r0], -r0
   1566c:      	andeq	r11, r0, r0, asr #25
   15670:      	andeq	r11, r0, r12, ror #31
   15674:      	andeq	r11, r0, r8, lsr #25
   15678:      	bx	lr
   1567c:      	mov	r0, #0
   15680:      	bx	lr
   15684:      	bx	lr
   15688:      	ldr	r12, [r0, #0x28]
   1568c:      	str	lr, [sp, #-0x4]!
   15690:      	cmp	r12, #0
   15694:      	sub	sp, sp, #12
   15698:      	beq	0x156b8 <wlxs_output_repaint+0x1b0> @ imm = #0x18
   1569c:      	ldr	lr, [r0, #0x8]
   156a0:      	mov	r3, r1
   156a4:      	str	r2, [sp]
   156a8:      	mov	r0, r12
   156ac:      	mov	r1, #2
   156b0:      	mov	r2, lr
   156b4:      	bl	0xca40 <wl_resource_post_event@plt> @ imm = #-0x8c7c
   156b8:      	add	sp, sp, #12
   156bc:      	ldr	pc, [sp], #4
   156c0:      	ldr	r12, [r0, #0x28]
   156c4:      	str	lr, [sp, #-0x4]!
   156c8:      	cmp	r12, #0
   156cc:      	sub	sp, sp, #12
   156d0:      	beq	0x156f0 <wlxs_output_repaint+0x1e8> @ imm = #0x18
   156d4:      	ldr	lr, [r0, #0x8]
   156d8:      	mov	r3, r1
   156dc:      	str	r2, [sp]
   156e0:      	mov	r0, r12
   156e4:      	mov	r1, #2
   156e8:      	mov	r2, lr
   156ec:      	bl	0xca40 <wl_resource_post_event@plt> @ imm = #-0x8cb4
   156f0:      	add	sp, sp, #12
   156f4:      	ldr	pc, [sp], #4
   156f8:      	push	{r4, r5, r6, lr}
   156fc:      	mov	r6, r3
   15700:      	ldr	r5, [r0, #0x30]
   15704:      	sub	sp, sp, #8
   15708:      	cmp	r5, #0
   1570c:      	beq	0x15730 <wlxs_output_repaint+0x228> @ imm = #0x1c
   15710:      	ldr	r4, [pc, #0x48]         @ 0x15760 <wlxs_output_repaint+0x258>
   15714:      	ldr	r12, [r0, #0x58]
   15718:      	add	r3, pc, r4
   1571c:      	cmp	r12, r3
   15720:      	beq	0x15738 <wlxs_output_repaint+0x230> @ imm = #0x10
   15724:      	add	r4, r3, #12
   15728:      	cmp	r12, r4
   1572c:      	beq	0x15738 <wlxs_output_repaint+0x230> @ imm = #0x4
   15730:      	add	sp, sp, #8
   15734:      	pop	{r4, r5, r6, pc}
   15738:      	ldr	lr, [r0, #0x54]
   1573c:      	mov	r3, r1
   15740:      	str	r2, [sp]
   15744:      	mov	r0, r5
   15748:      	str	r6, [sp, #0x4]
   1574c:      	mov	r1, #3
   15750:      	mov	r2, lr
   15754:      	bl	0xca40 <wl_resource_post_event@plt> @ imm = #-0x8d1c
   15758:      	add	sp, sp, #8
   1575c:      	pop	{r4, r5, r6, pc}
   15760:      	ldrdeq	r6, r7, [r1], -r4
   15764:      	push	{r4, r5, r6, lr}
   15768:      	mov	r4, r0
   1576c:      	sub	sp, sp, #8
   15770:      	add	r0, r0, #12
   15774:      	mov	r6, r2
   15778:      	mov	r5, r3
   1577c:      	bl	0x13024 <wlxs_load_image+0x6bc> @ imm = #-0x2760
   15780:      	ldr	r1, [r4, #0x24]
   15784:      	cmp	r1, #0
   15788:      	beq	0x157c0 <wlxs_output_repaint+0x2b8> @ imm = #0x30
   1578c:      	ldr	r0, [r4, #0x28]
   15790:      	cmp	r0, #0
   15794:      	beq	0x157c0 <wlxs_output_repaint+0x2b8> @ imm = #0x24
   15798:      	bl	0xc4d0 <wl_resource_get_client@plt> @ imm = #-0x92d0
   1579c:      	bl	0xca1c <wl_client_get_display@plt> @ imm = #-0x8d88
   157a0:      	bl	0xc698 <wl_display_next_serial@plt> @ imm = #-0x9110
   157a4:      	ldr	r3, [r4, #0x24]
   157a8:      	mov	r1, #0
   157ac:      	mov	r2, r0
   157b0:      	ldr	r0, [r4, #0x28]
   157b4:      	str	r6, [sp]
   157b8:      	str	r5, [sp, #0x4]
   157bc:      	bl	0xca40 <wl_resource_post_event@plt> @ imm = #-0x8d84
   157c0:      	add	sp, sp, #8
   157c4:      	pop	{r4, r5, r6, pc}
   157c8:      	push	{r3, r4, r5, r6, r7, lr}
   157cc:      	mov	r7, r1
   157d0:      	ldr	r1, [r0, #0x24]
   157d4:      	mov	r4, r0
   157d8:      	mov	r6, r2
   157dc:      	mov	r5, r3
   157e0:      	cmp	r1, #0
   157e4:      	beq	0x15814 <wlxs_output_repaint+0x30c> @ imm = #0x28
   157e8:      	ldr	r0, [r0, #0x28]
   157ec:      	cmp	r0, #0
   157f0:      	beq	0x15814 <wlxs_output_repaint+0x30c> @ imm = #0x1c
   157f4:      	bl	0xc4d0 <wl_resource_get_client@plt> @ imm = #-0x932c
   157f8:      	bl	0xca1c <wl_client_get_display@plt> @ imm = #-0x8de4
   157fc:      	bl	0xc698 <wl_display_next_serial@plt> @ imm = #-0x916c
   15800:      	mov	r1, #1
   15804:      	ldr	r3, [r4, #0x24]
   15808:      	mov	r2, r0
   1580c:      	ldr	r0, [r4, #0x28]
   15810:      	bl	0xca40 <wl_resource_post_event@plt> @ imm = #-0x8dd8
   15814:      	mov	r0, r4
   15818:      	mov	r1, r7
   1581c:      	mov	r2, r6
   15820:      	mov	r3, r5
   15824:      	bl	0x15764 <wlxs_output_repaint+0x25c> @ imm = #-0xc8
   15828:      	mov	r0, #1
   1582c:      	pop	{r3, r4, r5, r6, r7, pc}
   15830:      	add	r0, r0, #16
   15834:      	b	0xc6d4 <wl_list_remove@plt> @ imm = #-0x9168
   15838:      	mov	r0, r1
   1583c:      	b	0xc614 <wl_resource_destroy@plt> @ imm = #-0x9230
   15840:      	ldr	r1, [pc, #0x10]         @ 0x15858 <wlxs_output_repaint+0x350>
   15844:      	mov	r0, #1
   15848:      	ldr	r2, [pc, #0xc]          @ 0x1585c <wlxs_output_repaint+0x354>
   1584c:      	add	r1, pc, r1
   15850:      	add	r2, pc, r2
   15854:      	b	0x1e8a0 <wlxs_log>      @ imm = #0x9044
   15858:      	andeq	r11, r0, r4, lsr #29
   1585c:      	andeq	r11, r0, r4, lsl lr
   15860:      	push	{r4, lr}
   15864:      	mov	r4, r0
   15868:      	ldr	r0, [r0, #0x38]
   1586c:      	cmp	r0, #0
   15870:      	beq	0x15880 <wlxs_output_repaint+0x378> @ imm = #0x8
   15874:      	bl	0x170fc <wlxs_input_group_notify_touch_frame+0x4f0> @ imm = #0x1880
   15878:      	mov	r3, #0
   1587c:      	str	r3, [r4, #0x38]
   15880:      	add	r0, r4, #8
   15884:      	bl	0x130e0 <wlxs_load_image+0x778> @ imm = #-0x27ac
   15888:      	mov	r0, r4
   1588c:      	bl	0x1d570 <wlxs_unlink_list> @ imm = #0x7cdc
   15890:      	mov	r0, r4
   15894:      	pop	{r4, lr}
   15898:      	b	0xc728 <free@plt>       @ imm = #-0x9178
   1589c:      	ldr	r2, [pc, #0x40]         @ 0x158e4 <wlxs_output_repaint+0x3dc>
   158a0:      	mov	r3, #132
   158a4:      	push	{r4, lr}
   158a8:      	add	r2, pc, r2
   158ac:      	mov	r1, #104
   158b0:      	mov	r0, #1
   158b4:      	bl	0x1eb6c <wcalloc_real>  @ imm = #0x92b0
   158b8:      	mov	r4, r0
   158bc:      	bl	0xc590 <wl_list_init@plt> @ imm = #-0x9334
   158c0:      	add	r0, r4, #8
   158c4:      	mov	r1, r4
   158c8:      	bl	0x130a0 <wlxs_load_image+0x738> @ imm = #-0x2830
   158cc:      	ldr	r3, [pc, #0x14]         @ 0x158e8 <wlxs_output_repaint+0x3e0>
   158d0:      	mov	r0, r4
   158d4:      	add	r1, pc, r3
   158d8:      	add	r12, r1, #12
   158dc:      	str	r12, [r4, #0x58]
   158e0:      	pop	{r4, pc}
   158e4:      	andeq	r11, r0, r12, asr lr
   158e8:      	andeq	r6, r1, r8, lsl r5
   158ec:      	ldr	r12, [pc, #0xdc]        @ 0x159d0 <wlxs_output_repaint+0x4c8>
   158f0:      	push	{r4, r5, r6, r7, lr}
   158f4:      	mov	r5, r1
   158f8:      	ldr	r1, [pc, #0xd4]         @ 0x159d4 <wlxs_output_repaint+0x4cc>
   158fc:      	add	r12, pc, r12
   15900:      	sub	sp, sp, #20
   15904:      	mov	r4, r0
   15908:      	mov	r0, r5
   1590c:      	ldr	r1, [r12, r1]
   15910:      	bl	0xc824 <wl_resource_create@plt> @ imm = #-0x90f4
   15914:      	subs	r7, r0, #0
   15918:      	beq	0x15968 <wlxs_output_repaint+0x460> @ imm = #0x48
   1591c:      	ldr	r2, [pc, #0xb4]         @ 0x159d8 <wlxs_output_repaint+0x4d0>
   15920:      	ldr	r3, [pc, #0xb4]         @ 0x159dc <wlxs_output_repaint+0x4d4>
   15924:      	add	r6, pc, r2
   15928:      	mov	r2, r4
   1592c:      	add	r1, r6, #24
   15930:      	add	r3, pc, r3
   15934:      	bl	0xc74c <wl_resource_set_implementation@plt> @ imm = #-0x91f0
   15938:      	ldr	r0, [r4]
   1593c:      	add	r1, r7, #16
   15940:      	bl	0xc86c <wl_list_insert@plt> @ imm = #-0x90dc
   15944:      	ldr	r6, [r4, #0x2c]
   15948:      	cmp	r6, #0
   1594c:      	beq	0x15960 <wlxs_output_repaint+0x458> @ imm = #0xc
   15950:      	mov	r0, r6
   15954:      	bl	0xc4d0 <wl_resource_get_client@plt> @ imm = #-0x948c
   15958:      	cmp	r5, r0
   1595c:      	beq	0x15978 <wlxs_output_repaint+0x470> @ imm = #0x14
   15960:      	add	sp, sp, #20
   15964:      	pop	{r4, r5, r6, r7, pc}
   15968:      	mov	r0, r5
   1596c:      	bl	0xc4f4 <wl_client_post_no_memory@plt> @ imm = #-0x9480
   15970:      	add	sp, sp, #20
   15974:      	pop	{r4, r5, r6, r7, pc}
   15978:      	add	r5, r4, #8
   1597c:      	mov	r1, r6
   15980:      	ldr	r2, [r4, #0x4c]
   15984:      	mov	r0, r5
   15988:      	ldr	r3, [r4, #0x50]
   1598c:      	bl	0x15764 <wlxs_output_repaint+0x25c> @ imm = #-0x230
   15990:      	ldr	r12, [r4, #0x8]
   15994:      	ldr	r3, [r4, #0xc]
   15998:      	mov	r0, r5
   1599c:      	add	r1, sp, #8
   159a0:      	add	r2, sp, #12
   159a4:      	str	r12, [sp, #0x8]
   159a8:      	str	r3, [sp, #0xc]
   159ac:      	bl	0x131b0 <wlxs_load_image+0x848> @ imm = #-0x2804
   159b0:      	ldr	r2, [r4, #0x10]
   159b4:      	mov	r0, r7
   159b8:      	ldr	r4, [sp, #0xc]
   159bc:      	mov	r1, #2
   159c0:      	ldr	r3, [sp, #0x8]
   159c4:      	str	r4, [sp]
   159c8:      	bl	0xca40 <wl_resource_post_event@plt> @ imm = #-0x8f90
   159cc:      	b	0x15960 <wlxs_output_repaint+0x458> @ imm = #-0x74
   159d0:      	andeq	r6, r1, r8, lsr #2
   159d4:      	andeq	r0, r0, r8, asr #4
   159d8:      	andeq	r6, r1, r8, asr #9
   159dc:      	<unknown>
   159e0:      	ldr	r3, [r0, #0x54]
   159e4:      	cmp	r3, r1
   159e8:      	addeq	r0, r0, #8
   159ec:      	movne	r0, #0
   159f0:      	bx	lr
   159f4:      	add	r0, r0, #20
   159f8:      	bx	lr
   159fc:      	ldr	r3, [pc, #0x18]         @ 0x15a1c <wlxs_output_repaint+0x514>
   15a00:      	ldr	r0, [r0, #0x58]
   15a04:      	add	r1, pc, r3
   15a08:      	add	r2, r1, #12
   15a0c:      	subs	r12, r0, r2
   15a10:      	rsbs	r3, r12, #0
   15a14:      	adcs	r0, r3, r12
   15a18:      	bx	lr
   15a1c:      	andeq	r6, r1, r8, ror #7

00015a20 <wlxs_input_group_notify_motion>:
   15a20:      	cmp	r0, #0
   15a24:      	push	{r4, lr}
   15a28:      	mov	r4, r2
   15a2c:      	sub	sp, sp, #8
   15a30:      	beq	0x15a78 <wlxs_input_group_notify_motion+0x58> @ imm = #0x40
   15a34:      	ldr	r12, [r0, #0x8]
   15a38:      	cmp	r12, #0
   15a3c:      	beq	0x15a70 <wlxs_input_group_notify_motion+0x50> @ imm = #0x2c
   15a40:      	ldr	r2, [r12, #0x58]
   15a44:      	cmp	r2, #0
   15a48:      	beq	0x15a9c <wlxs_input_group_notify_motion+0x7c> @ imm = #0x4c
   15a4c:      	ldr	lr, [r0, #0x14]
   15a50:      	mov	r2, r1
   15a54:      	str	r3, [sp]
   15a58:      	add	r0, r12, #8
   15a5c:      	mov	r3, r4
   15a60:      	mov	r4, #0
   15a64:      	mov	r1, lr
   15a68:      	str	r4, [sp, #0x4]
   15a6c:      	bl	0x1337c <wlxs_load_image+0xa14> @ imm = #-0x26f8
   15a70:      	add	sp, sp, #8
   15a74:      	pop	{r4, pc}
   15a78:      	ldr	r2, [pc, #0x40]         @ 0x15ac0 <wlxs_input_group_notify_motion+0xa0>
   15a7c:      	ldr	r4, [pc, #0x40]         @ 0x15ac4 <wlxs_input_group_notify_motion+0xa4>
   15a80:      	ldr	r1, [pc, #0x40]         @ 0x15ac8 <wlxs_input_group_notify_motion+0xa8>
   15a84:      	add	lr, pc, r2
   15a88:      	add	r0, pc, r4
   15a8c:      	mov	r2, #219
   15a90:      	add	r3, lr, #20
   15a94:      	add	r1, pc, r1
   15a98:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x93d8
   15a9c:      	ldr	r3, [pc, #0x28]         @ 0x15acc <wlxs_input_group_notify_motion+0xac>
   15aa0:      	mov	r2, #226
   15aa4:      	ldr	r0, [pc, #0x24]         @ 0x15ad0 <wlxs_input_group_notify_motion+0xb0>
   15aa8:      	ldr	r12, [pc, #0x24]        @ 0x15ad4 <wlxs_input_group_notify_motion+0xb4>
   15aac:      	add	r1, pc, r3
   15ab0:      	add	r3, r1, #20
   15ab4:      	add	r0, pc, r0
   15ab8:      	add	r1, pc, r12
   15abc:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x93fc
   15ac0:      	andeq	r11, r0, r0, ror #23
   15ac4:      	andeq	r10, r0, r0, lsr #16
   15ac8:      	andeq	r11, r0, r0, ror r12
   15acc:      	strheq	r11, [r0], -r8
   15ad0:      	andeq	r11, r0, r12, asr r12
   15ad4:      	andeq	r11, r0, r12, asr #24

00015ad8 <wlxs_input_group_notify_button>:
   15ad8:      	push	{r4, r5, r6, r7, r8, r9, r10, lr}
   15adc:      	subs	r5, r0, #0
   15ae0:      	sub	sp, sp, #8
   15ae4:      	mov	r7, r1
   15ae8:      	mov	r8, r2
   15aec:      	mov	r6, r3
   15af0:      	beq	0x15c5c <wlxs_input_group_notify_button+0x184> @ imm = #0x164
   15af4:      	ldr	r4, [r5, #0x8]
   15af8:      	cmp	r4, #0
   15afc:      	beq	0x15bb8 <wlxs_input_group_notify_button+0xe0> @ imm = #0xb4
   15b00:      	cmp	r3, #0
   15b04:      	beq	0x15b68 <wlxs_input_group_notify_button+0x90> @ imm = #0x5c
   15b08:      	ldr	r2, [r4, #0x60]
   15b0c:      	add	r9, r4, #8
   15b10:      	cmp	r2, #0
   15b14:      	beq	0x15c30 <wlxs_input_group_notify_button+0x158> @ imm = #0x114
   15b18:      	add	r10, r2, #1
   15b1c:      	ldr	r2, [r4, #0xc]
   15b20:      	ldr	r1, [r5, #0x14]
   15b24:      	mov	r12, #1
   15b28:      	ldr	r3, [r4, #0x8]
   15b2c:      	mov	r0, r9
   15b30:      	str	r10, [r4, #0x60]
   15b34:      	stm	sp, {r2, r12}
   15b38:      	mov	r2, r7
   15b3c:      	bl	0x1337c <wlxs_load_image+0xa14> @ imm = #-0x27c8
   15b40:      	ldrb	r2, [r5, #0x50]
   15b44:      	cmp	r2, #0
   15b48:      	beq	0x15bc0 <wlxs_input_group_notify_button+0xe8> @ imm = #0x70
   15b4c:      	ldr	r1, [r4, #0x2c]
   15b50:      	cmp	r1, #0
   15b54:      	beq	0x15be8 <wlxs_input_group_notify_button+0x110> @ imm = #0x8c
   15b58:      	mov	r0, r5
   15b5c:      	bl	0x16090 <wlxs_input_group_set_keyboard_focus> @ imm = #0x52c
   15b60:      	ldr	r5, [r4, #0x2c]
   15b64:      	b	0x15bc4 <wlxs_input_group_notify_button+0xec> @ imm = #0x58
   15b68:      	ldr	r0, [r4, #0x60]
   15b6c:      	cmp	r0, #0
   15b70:      	beq	0x15b84 <wlxs_input_group_notify_button+0xac> @ imm = #0xc
   15b74:      	sub	r9, r0, #1
   15b78:      	str	r9, [r4, #0x60]
   15b7c:      	cmp	r9, #0
   15b80:      	beq	0x15c04 <wlxs_input_group_notify_button+0x12c> @ imm = #0x7c
   15b84:      	add	r9, r4, #8
   15b88:      	mov	r10, r6
   15b8c:      	ldr	r12, [r4, #0xc]
   15b90:      	mov	lr, #1
   15b94:      	mov	r0, r9
   15b98:      	str	lr, [sp, #0x4]
   15b9c:      	mov	r2, r7
   15ba0:      	str	r12, [sp]
   15ba4:      	ldr	r1, [r5, #0x14]
   15ba8:      	ldr	r3, [r4, #0x8]
   15bac:      	bl	0x1337c <wlxs_load_image+0xa14> @ imm = #-0x2838
   15bb0:      	cmp	r10, #0
   15bb4:      	beq	0x15be8 <wlxs_input_group_notify_button+0x110> @ imm = #0x2c
   15bb8:      	add	sp, sp, #8
   15bbc:      	pop	{r4, r5, r6, r7, r8, r9, r10, pc}
   15bc0:      	ldr	r5, [r4, #0x2c]
   15bc4:      	cmp	r5, #0
   15bc8:      	beq	0x15be8 <wlxs_input_group_notify_button+0x110> @ imm = #0x18
   15bcc:      	ldr	r1, [r4, #0x60]
   15bd0:      	cmp	r1, #2
   15bd4:      	bne	0x15be8 <wlxs_input_group_notify_button+0x110> @ imm = #0xc
   15bd8:      	ldr	r12, [r4, #0x64]
   15bdc:      	movw	r3, #0x111
   15be0:      	cmp	r12, r3
   15be4:      	beq	0x15c4c <wlxs_input_group_notify_button+0x174> @ imm = #0x60
   15be8:      	mov	r0, r4
   15bec:      	mov	r1, r7
   15bf0:      	mov	r2, r8
   15bf4:      	mov	r3, r6
   15bf8:      	add	sp, sp, #8
   15bfc:      	pop	{r4, r5, r6, r7, r8, r9, r10, lr}
   15c00:      	b	0x156f8 <wlxs_output_repaint+0x1f0> @ imm = #-0x510
   15c04:      	mov	r0, r4
   15c08:      	add	r9, r4, #8
   15c0c:      	bl	0x156f8 <wlxs_output_repaint+0x1f0> @ imm = #-0x51c
   15c10:      	ldr	r1, [pc, #0x68]         @ 0x15c80 <wlxs_input_group_notify_button+0x1a8>
   15c14:      	mov	r0, r9
   15c18:      	mov	r2, r6
   15c1c:      	add	r3, pc, r1
   15c20:      	mov	r10, #1
   15c24:      	add	r1, r3, #12
   15c28:      	bl	0x1311c <wlxs_load_image+0x7b4> @ imm = #-0x2b14
   15c2c:      	b	0x15b8c <wlxs_input_group_notify_button+0xb4> @ imm = #-0xa8
   15c30:      	ldr	r0, [pc, #0x4c]         @ 0x15c84 <wlxs_input_group_notify_button+0x1ac>
   15c34:      	str	r8, [r4, #0x64]
   15c38:      	add	r1, pc, r0
   15c3c:      	mov	r0, r9
   15c40:      	bl	0x1311c <wlxs_load_image+0x7b4> @ imm = #-0x2b2c
   15c44:      	ldr	r2, [r4, #0x60]
   15c48:      	b	0x15b18 <wlxs_input_group_notify_button+0x40> @ imm = #-0x138
   15c4c:      	mov	r0, r9
   15c50:      	add	sp, sp, #8
   15c54:      	pop	{r4, r5, r6, r7, r8, r9, r10, lr}
   15c58:      	b	0x19164 <wlxs_inner_rect+0xa58> @ imm = #0x3504
   15c5c:      	ldr	r7, [pc, #0x24]         @ 0x15c88 <wlxs_input_group_notify_button+0x1b0>
   15c60:      	mov	r2, #248
   15c64:      	ldr	r6, [pc, #0x20]         @ 0x15c8c <wlxs_input_group_notify_button+0x1b4>
   15c68:      	ldr	r4, [pc, #0x20]         @ 0x15c90 <wlxs_input_group_notify_button+0x1b8>
   15c6c:      	add	r8, pc, r7
   15c70:      	add	r0, pc, r6
   15c74:      	add	r3, r8, #52
   15c78:      	add	r1, pc, r4
   15c7c:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x95bc
   15c80:      	ldrdeq	r6, r7, [r1], -r0
   15c84:      	strheq	r6, [r1], -r4
   15c88:      	strdeq	r11, r12, [r0], -r8
   15c8c:      	andeq	r10, r0, r8, lsr r6
   15c90:      	andeq	r11, r0, r12, lsl #21

00015c94 <wlxs_input_group_notify_axis>:
   15c94:      	cmp	r0, #0
   15c98:      	mov	r12, r2
   15c9c:      	str	lr, [sp, #-0x4]!
   15ca0:      	sub	sp, sp, #12
   15ca4:      	beq	0x15cdc <wlxs_input_group_notify_axis+0x48> @ imm = #0x30
   15ca8:      	ldr	r0, [r0, #0x8]
   15cac:      	cmp	r0, #0
   15cb0:      	beq	0x15cd4 <wlxs_input_group_notify_axis+0x40> @ imm = #0x1c
   15cb4:      	ldr	r0, [r0, #0x30]
   15cb8:      	cmp	r0, #0
   15cbc:      	beq	0x15cd4 <wlxs_input_group_notify_axis+0x40> @ imm = #0x10
   15cc0:      	str	r3, [sp]
   15cc4:      	mov	r2, r1
   15cc8:      	mov	r3, r12
   15ccc:      	mov	r1, #4
   15cd0:      	bl	0xca40 <wl_resource_post_event@plt> @ imm = #-0x9298
   15cd4:      	add	sp, sp, #12
   15cd8:      	ldr	pc, [sp], #4
   15cdc:      	ldr	r3, [pc, #0x1c]         @ 0x15d00 <wlxs_input_group_notify_axis+0x6c>
   15ce0:      	movw	r2, #0x132
   15ce4:      	ldr	lr, [pc, #0x18]         @ 0x15d04 <wlxs_input_group_notify_axis+0x70>
   15ce8:      	ldr	r12, [pc, #0x18]        @ 0x15d08 <wlxs_input_group_notify_axis+0x74>
   15cec:      	add	r1, pc, r3
   15cf0:      	add	r3, r1, #84
   15cf4:      	add	r0, pc, lr
   15cf8:      	add	r1, pc, r12
   15cfc:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x963c
   15d00:      	andeq	r11, r0, r8, ror r9
   15d04:      	strheq	r10, [r0], -r4
   15d08:      	andeq	r11, r0, r12, lsl #20
   15d0c:      	push	{r3, r4, r5, lr}
   15d10:      	mov	r5, r1
   15d14:      	mov	r4, r0
   15d18:      	mov	r1, #1
   15d1c:      	mov	r0, r5
   15d20:      	bl	0x102e8 <wlxs_compositor_get_views_table+0xd30> @ imm = #-0x5a40
   15d24:      	ldr	r3, [r4, #0x38]
   15d28:      	cmp	r3, #0
   15d2c:      	mov	r1, r0
   15d30:      	bne	0x15d4c <wlxs_input_group_notify_axis+0xb8> @ imm = #0x14
   15d34:      	cmp	r0, #0
   15d38:      	popeq	{r3, r4, r5, pc}
   15d3c:      	mov	r0, r5
   15d40:      	bl	0x16f04 <wlxs_input_group_notify_touch_frame+0x2f8> @ imm = #0x11bc
   15d44:      	str	r0, [r4, #0x38]
   15d48:      	pop	{r3, r4, r5, pc}
   15d4c:      	ldr	r0, [pc, #0x1c]         @ 0x15d70 <wlxs_input_group_notify_axis+0xdc>
   15d50:      	movw	r2, #0x13e
   15d54:      	ldr	r4, [pc, #0x18]         @ 0x15d74 <wlxs_input_group_notify_axis+0xe0>
   15d58:      	ldr	r5, [pc, #0x18]         @ 0x15d78 <wlxs_input_group_notify_axis+0xe4>
   15d5c:      	add	r1, pc, r0
   15d60:      	add	r3, r1, #116
   15d64:      	add	r0, pc, r4
   15d68:      	add	r1, pc, r5
   15d6c:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x96ac
   15d70:      	andeq	r11, r0, r8, lsl #18
   15d74:      	strheq	r11, [r0], -r12
   15d78:      	muleq	r0, r12, r9
   15d7c:      	push	{r4, lr}
   15d80:      	mov	r4, r0
   15d84:      	ldr	r0, [r0, #0x38]
   15d88:      	bl	0x170fc <wlxs_input_group_notify_touch_frame+0x4f0> @ imm = #0x136c
   15d8c:      	mov	r3, #0
   15d90:      	str	r3, [r4, #0x38]
   15d94:      	pop	{r4, pc}
   15d98:      	ldr	r0, [r0, #0x38]
   15d9c:      	adds	r0, r0, #0
   15da0:      	movne	r0, #1
   15da4:      	bx	lr
   15da8:      	add	r0, r0, #16
   15dac:      	b	0xc6d4 <wl_list_remove@plt> @ imm = #-0x96e0
   15db0:      	mov	r0, r1
   15db4:      	b	0xc614 <wl_resource_destroy@plt> @ imm = #-0x97a8
   15db8:      	push	{r4, r5, r6, r7, r8, lr}
   15dbc:      	mov	r4, r0
   15dc0:      	sub	sp, sp, #16
   15dc4:      	add	r0, r0, #8
   15dc8:      	mov	r5, r1
   15dcc:      	bl	0x13024 <wlxs_load_image+0x6bc> @ imm = #-0x2db0
   15dd0:      	ldr	r6, [r4, #0x24]
   15dd4:      	cmp	r5, #0
   15dd8:      	cmpne	r6, #0
   15ddc:      	beq	0x15e38 <wlxs_input_group_notify_axis+0x1a4> @ imm = #0x54
   15de0:      	mov	r0, r5
   15de4:      	bl	0xc4d0 <wl_resource_get_client@plt> @ imm = #-0x991c
   15de8:      	bl	0xca1c <wl_client_get_display@plt> @ imm = #-0x93d4
   15dec:      	bl	0xc698 <wl_display_next_serial@plt> @ imm = #-0x975c
   15df0:      	ldr	r8, [r4, #0x3c]
   15df4:      	ldr	lr, [r4, #0x40]
   15df8:      	mov	r1, #4
   15dfc:      	ldr	r12, [r4, #0x44]
   15e00:      	ldr	r3, [r4, #0x38]
   15e04:      	stm	sp, {r8, lr}
   15e08:      	str	r12, [sp, #0x8]
   15e0c:      	mov	r2, r0
   15e10:      	mov	r7, r0
   15e14:      	mov	r0, r6
   15e18:      	bl	0xca40 <wl_resource_post_event@plt> @ imm = #-0x93e0
   15e1c:      	add	r1, r4, #44
   15e20:      	mov	r2, r7
   15e24:      	str	r1, [sp]
   15e28:      	mov	r0, r6
   15e2c:      	mov	r3, r5
   15e30:      	mov	r1, #1
   15e34:      	bl	0xca40 <wl_resource_post_event@plt> @ imm = #-0x93fc
   15e38:      	add	sp, sp, #16
   15e3c:      	pop	{r4, r5, r6, r7, r8, pc}
   15e40:      	ldr	r3, [r1, #0x8]
   15e44:      	push	{r4, r5, lr}
   15e48:      	cmp	r3, #0
   15e4c:      	sub	sp, sp, #12
   15e50:      	mov	r4, r1
   15e54:      	mov	r5, r0
   15e58:      	beq	0x15e6c <wlxs_input_group_notify_axis+0x1d8> @ imm = #0xc
   15e5c:      	mov	r0, r1
   15e60:      	blx	r3
   15e64:      	cmp	r0, #0
   15e68:      	beq	0x15e88 <wlxs_input_group_notify_axis+0x1f4> @ imm = #0x18
   15e6c:      	ldr	r12, [r4, #0x14]
   15e70:      	mov	r0, r5
   15e74:      	ldr	r2, [r4, #0x10]
   15e78:      	mov	r1, #0
   15e7c:      	ldr	r3, [r4, #0xc]
   15e80:      	str	r12, [sp]
   15e84:      	bl	0xca40 <wl_resource_post_event@plt> @ imm = #-0x944c
   15e88:      	add	sp, sp, #12
   15e8c:      	pop	{r4, r5, pc}
   15e90:      	ldr	r2, [pc, #0x40]         @ 0x15ed8 <wlxs_input_group_notify_axis+0x244>
   15e94:      	mov	r3, #37
   15e98:      	push	{r4, lr}
   15e9c:      	add	r2, pc, r2
   15ea0:      	mov	r1, #88
   15ea4:      	mov	r0, #1
   15ea8:      	bl	0x1eb6c <wcalloc_real>  @ imm = #0x8cbc
   15eac:      	mov	r4, r0
   15eb0:      	bl	0xc590 <wl_list_init@plt> @ imm = #-0x9928
   15eb4:      	add	r0, r4, #44
   15eb8:      	bl	0xc968 <wl_array_init@plt> @ imm = #-0x9558
   15ebc:      	add	r0, r4, #8
   15ec0:      	mov	r1, r4
   15ec4:      	bl	0x12fc0 <wlxs_load_image+0x658> @ imm = #-0x2f0c
   15ec8:      	add	r0, r4, #72
   15ecc:      	bl	0x13784 <wlxs_load_image+0xe1c> @ imm = #-0x2750
   15ed0:      	mov	r0, r4
   15ed4:      	pop	{r4, pc}
   15ed8:      	andeq	r11, r0, r8, ror #17
   15edc:      	push	{r4, lr}
   15ee0:      	mov	r4, r0
   15ee4:      	add	r0, r0, #72
   15ee8:      	bl	0x137a8 <wlxs_load_image+0xe40> @ imm = #-0x2748
   15eec:      	mov	r0, r4
   15ef0:      	bl	0x1d570 <wlxs_unlink_list> @ imm = #0x7678
   15ef4:      	add	r0, r4, #8
   15ef8:      	bl	0x1300c <wlxs_load_image+0x6a4> @ imm = #-0x2ef4
   15efc:      	add	r0, r4, #44
   15f00:      	bl	0xc65c <wl_array_release@plt> @ imm = #-0x98ac
   15f04:      	mov	r0, r4
   15f08:      	pop	{r4, lr}
   15f0c:      	b	0xc728 <free@plt>       @ imm = #-0x97ec
   15f10:      	ldr	r12, [pc, #0xb4]        @ 0x15fcc <wlxs_input_group_notify_axis+0x338>
   15f14:      	push	{r3, r4, r5, r6, r7, lr}
   15f18:      	mov	r5, r1
   15f1c:      	ldr	r1, [pc, #0xac]         @ 0x15fd0 <wlxs_input_group_notify_axis+0x33c>
   15f20:      	add	r12, pc, r12
   15f24:      	mov	r4, r0
   15f28:      	mov	r0, r5
   15f2c:      	ldr	r1, [r12, r1]
   15f30:      	bl	0xc824 <wl_resource_create@plt> @ imm = #-0x9714
   15f34:      	subs	r6, r0, #0
   15f38:      	beq	0x15fac <wlxs_input_group_notify_axis+0x318> @ imm = #0x6c
   15f3c:      	ldr	r2, [pc, #0x90]         @ 0x15fd4 <wlxs_input_group_notify_axis+0x340>
   15f40:      	ldr	r3, [pc, #0x90]         @ 0x15fd8 <wlxs_input_group_notify_axis+0x344>
   15f44:      	add	r1, pc, r2
   15f48:      	mov	r2, r4
   15f4c:      	add	r3, pc, r3
   15f50:      	bl	0xc74c <wl_resource_set_implementation@plt> @ imm = #-0x980c
   15f54:      	mov	r0, r6
   15f58:      	ldr	r7, [r4]
   15f5c:      	bl	0xc9d4 <wl_resource_get_link@plt> @ imm = #-0x9590
   15f60:      	mov	r1, r0
   15f64:      	mov	r0, r7
   15f68:      	bl	0xc86c <wl_list_insert@plt> @ imm = #-0x9704
   15f6c:      	ldr	r1, [r4, #0x48]
   15f70:      	cmp	r1, #0
   15f74:      	beq	0x15fb8 <wlxs_input_group_notify_axis+0x324> @ imm = #0x3c
   15f78:      	mov	r0, r6
   15f7c:      	bl	0x15e40 <wlxs_input_group_notify_axis+0x1ac> @ imm = #-0x144
   15f80:      	ldr	r6, [r4, #0x20]
   15f84:      	cmp	r6, #0
   15f88:      	popeq	{r3, r4, r5, r6, r7, pc}
   15f8c:      	mov	r0, r6
   15f90:      	bl	0xc4d0 <wl_resource_get_client@plt> @ imm = #-0x9ac8
   15f94:      	cmp	r5, r0
   15f98:      	popne	{r3, r4, r5, r6, r7, pc}
   15f9c:      	mov	r0, r4
   15fa0:      	mov	r1, r6
   15fa4:      	pop	{r3, r4, r5, r6, r7, lr}
   15fa8:      	b	0x15db8 <wlxs_input_group_notify_axis+0x124> @ imm = #-0x1f8
   15fac:      	mov	r0, r5
   15fb0:      	pop	{r3, r4, r5, r6, r7, lr}
   15fb4:      	b	0xc4f4 <wl_client_post_no_memory@plt> @ imm = #-0x9ac8
   15fb8:      	ldr	lr, [pc, #0x1c]         @ 0x15fdc <wlxs_input_group_notify_axis+0x348>
   15fbc:      	mov	r0, r1
   15fc0:      	add	r1, pc, lr
   15fc4:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0x88d4
   15fc8:      	b	0x15f80 <wlxs_input_group_notify_axis+0x2ec> @ imm = #-0x50
   15fcc:      	andeq	r5, r1, r4, lsl #22
   15fd0:      	andeq	r0, r0, r12, asr #4
   15fd4:      	andeq	r5, r1, r8, asr #29
   15fd8:      	<unknown>
   15fdc:      	ldrdeq	r11, r12, [r0], -r0
   15fe0:      	add	r0, r0, #8
   15fe4:      	bx	lr
   15fe8:      	push	{r4, r5, r6, lr}
   15fec:      	subs	r6, r1, #0
   15ff0:      	mov	r5, r0
   15ff4:      	beq	0x16040 <wlxs_input_group_notify_axis+0x3ac> @ imm = #0x44
   15ff8:      	ldr	r3, [r0, #0x48]
   15ffc:      	cmp	r3, r6
   16000:      	beq	0x16040 <wlxs_input_group_notify_axis+0x3ac> @ imm = #0x38
   16004:      	ldr	r4, [r0, #0x4]
   16008:      	cmp	r4, #0
   1600c:      	beq	0x16068 <wlxs_input_group_notify_axis+0x3d4> @ imm = #0x54
   16010:      	cmp	r0, r4
   16014:      	sub	r4, r4, #16
   16018:      	beq	0x16040 <wlxs_input_group_notify_axis+0x3ac> @ imm = #0x20
   1601c:      	mov	r0, r4
   16020:      	mov	r1, r6
   16024:      	bl	0x15e40 <wlxs_input_group_notify_axis+0x1ac> @ imm = #-0x1ec
   16028:      	ldr	r0, [r4, #0x14]
   1602c:      	cmp	r0, #0
   16030:      	beq	0x16050 <wlxs_input_group_notify_axis+0x3bc> @ imm = #0x18
   16034:      	cmp	r5, r0
   16038:      	sub	r4, r0, #16
   1603c:      	bne	0x1601c <wlxs_input_group_notify_axis+0x388> @ imm = #-0x28
   16040:      	add	r0, r5, #72
   16044:      	mov	r1, r6
   16048:      	pop	{r4, r5, r6, lr}
   1604c:      	b	0x13810 <wlxs_load_image+0xea8> @ imm = #-0x2844
   16050:      	ldr	r1, [pc, #0x28]         @ 0x16080 <wlxs_input_group_notify_axis+0x3ec>
   16054:      	mov	r2, #145
   16058:      	ldr	r12, [pc, #0x24]        @ 0x16084 <wlxs_input_group_notify_axis+0x3f0>
   1605c:      	add	r0, pc, r1
   16060:      	add	r1, pc, r12
   16064:      	bl	0x1ea54 <npe_abort>     @ imm = #0x89e8
   16068:      	ldr	r2, [pc, #0x18]         @ 0x16088 <wlxs_input_group_notify_axis+0x3f4>
   1606c:      	ldr	lr, [pc, #0x18]         @ 0x1608c <wlxs_input_group_notify_axis+0x3f8>
   16070:      	add	r0, pc, r2
   16074:      	mov	r2, #145
   16078:      	add	r1, pc, lr
   1607c:      	bl	0x1ea54 <npe_abort>     @ imm = #0x89d0
   16080:      	andeq	r11, r0, r8, ror #14
   16084:      	andeq	r11, r0, r4, lsr #14
   16088:      	andeq	r11, r0, r0, lsr r7
   1608c:      	andeq	r11, r0, r12, lsl #14

00016090 <wlxs_input_group_set_keyboard_focus>:
   16090:      	cmp	r0, #0
   16094:      	push	{r3, r4, r5, r6, r7, lr}
   16098:      	mov	r7, r1
   1609c:      	beq	0x16104 <wlxs_input_group_set_keyboard_focus+0x74> @ imm = #0x60
   160a0:      	ldr	r4, [r0, #0xc]
   160a4:      	cmp	r4, #0
   160a8:      	popeq	{r3, r4, r5, r6, r7, pc}
   160ac:      	ldr	r5, [r4, #0x24]
   160b0:      	ldr	r6, [r4, #0x20]
   160b4:      	cmp	r6, #0
   160b8:      	cmpne	r5, #0
   160bc:      	bne	0x160d0 <wlxs_input_group_set_keyboard_focus+0x40> @ imm = #0xc
   160c0:      	mov	r0, r4
   160c4:      	mov	r1, r7
   160c8:      	pop	{r3, r4, r5, r6, r7, lr}
   160cc:      	b	0x15db8 <wlxs_input_group_notify_axis+0x124> @ imm = #-0x31c
   160d0:      	mov	r0, r5
   160d4:      	bl	0xc4d0 <wl_resource_get_client@plt> @ imm = #-0x9c0c
   160d8:      	bl	0xca1c <wl_client_get_display@plt> @ imm = #-0x96c4
   160dc:      	bl	0xc698 <wl_display_next_serial@plt> @ imm = #-0x9a4c
   160e0:      	mov	r3, r6
   160e4:      	mov	r1, #2
   160e8:      	mov	r2, r0
   160ec:      	mov	r0, r5
   160f0:      	bl	0xca40 <wl_resource_post_event@plt> @ imm = #-0x96b8
   160f4:      	mov	r0, r4
   160f8:      	mov	r1, r7
   160fc:      	pop	{r3, r4, r5, r6, r7, lr}
   16100:      	b	0x15db8 <wlxs_input_group_notify_axis+0x124> @ imm = #-0x350
   16104:      	ldr	r0, [pc, #0x18]         @ 0x16124 <wlxs_input_group_set_keyboard_focus+0x94>
   16108:      	mov	r2, #157
   1610c:      	ldr	r1, [pc, #0x14]         @ 0x16128 <wlxs_input_group_set_keyboard_focus+0x98>
   16110:      	ldr	r3, [pc, #0x14]         @ 0x1612c <wlxs_input_group_set_keyboard_focus+0x9c>
   16114:      	add	r0, pc, r0
   16118:      	add	r1, pc, r1
   1611c:      	add	r3, pc, r3
   16120:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x9a60
   16124:      	muleq	r0, r4, r1
   16128:      	andeq	r11, r0, r12, ror #12
   1612c:      	andeq	r11, r0, r8, lsr #12

00016130 <wlxs_input_group_notify_key>:
   16130:      	push	{r4, r5, r6, r7, r8, r9, lr}
   16134:      	subs	r4, r0, #0
   16138:      	sub	sp, sp, #20
   1613c:      	mov	r9, r1
   16140:      	mov	r6, r2
   16144:      	mov	r8, r3
   16148:      	beq	0x162e0 <wlxs_input_group_notify_key+0x1b0> @ imm = #0x190
   1614c:      	ldr	r7, [r4, #0xc]
   16150:      	cmp	r7, #0
   16154:      	beq	0x16230 <wlxs_input_group_notify_key+0x100> @ imm = #0xd4
   16158:      	ldr	r5, [r7, #0x24]
   1615c:      	cmp	r5, #0
   16160:      	beq	0x1618c <wlxs_input_group_notify_key+0x5c> @ imm = #0x24
   16164:      	mov	r0, r5
   16168:      	bl	0xc4d0 <wl_resource_get_client@plt> @ imm = #-0x9ca0
   1616c:      	bl	0xca1c <wl_client_get_display@plt> @ imm = #-0x9758
   16170:      	bl	0xc698 <wl_display_next_serial@plt> @ imm = #-0x9ae0
   16174:      	stm	sp, {r6, r8}
   16178:      	mov	r3, r9
   1617c:      	mov	r1, #3
   16180:      	mov	r2, r0
   16184:      	mov	r0, r5
   16188:      	bl	0xca40 <wl_resource_post_event@plt> @ imm = #-0x9750
   1618c:      	ldr	r4, [r4, #0x40]
   16190:      	cmp	r4, #0
   16194:      	beq	0x161b4 <wlxs_input_group_notify_key+0x84> @ imm = #0x18
   16198:      	ldr	r3, [r4, #0x8]
   1619c:      	cmp	r3, #0
   161a0:      	beq	0x16238 <wlxs_input_group_notify_key+0x108> @ imm = #0x90
   161a4:      	mov	r0, r4
   161a8:      	blx	r3
   161ac:      	cmp	r0, #0
   161b0:      	bne	0x16238 <wlxs_input_group_notify_key+0x108> @ imm = #0x80
   161b4:      	ldr	r2, [r7, #0x2c]
   161b8:      	ldr	r3, [r7, #0x34]
   161bc:      	lsrs	r0, r2, #2
   161c0:      	beq	0x162d8 <wlxs_input_group_notify_key+0x1a8> @ imm = #0x110
   161c4:      	ldr	r1, [r3]
   161c8:      	cmp	r1, r6
   161cc:      	addne	r12, r3, #4
   161d0:      	movne	r1, #0
   161d4:      	bne	0x161f0 <wlxs_input_group_notify_key+0xc0> @ imm = #0x14
   161d8:      	b	0x162a8 <wlxs_input_group_notify_key+0x178> @ imm = #0xc8
   161dc:      	mov	r4, r12
   161e0:      	add	r12, r12, #4
   161e4:      	ldr	r9, [r4]
   161e8:      	cmp	r9, r6
   161ec:      	beq	0x162b0 <wlxs_input_group_notify_key+0x180> @ imm = #0xbc
   161f0:      	add	r1, r1, #1
   161f4:      	cmp	r1, r0
   161f8:      	bne	0x161dc <wlxs_input_group_notify_key+0xac> @ imm = #-0x24
   161fc:      	subs	r12, r1, r0
   16200:      	rsbs	r5, r12, #0
   16204:      	adcs	r2, r5, r12
   16208:      	cmp	r8, #0
   1620c:      	moveq	r2, #0
   16210:      	cmp	r2, #0
   16214:      	beq	0x16230 <wlxs_input_group_notify_key+0x100> @ imm = #0x14
   16218:      	add	r0, r7, #44
   1621c:      	mov	r1, #4
   16220:      	bl	0xc77c <wl_array_add@plt> @ imm = #-0x9aac
   16224:      	cmp	r0, #0
   16228:      	strne	r6, [r0]
   1622c:      	beq	0x16304 <wlxs_input_group_notify_key+0x1d4> @ imm = #0xd0
   16230:      	add	sp, sp, #20
   16234:      	pop	{r4, r5, r6, r7, r8, r9, pc}
   16238:      	ldr	r12, [r4, #0x18]
   1623c:      	cmp	r12, #0
   16240:      	beq	0x161b4 <wlxs_input_group_notify_key+0x84> @ imm = #-0x94
   16244:      	mov	r0, r4
   16248:      	add	r1, r7, #56
   1624c:      	mov	r2, r6
   16250:      	mov	r3, r8
   16254:      	blx	r12
   16258:      	cmp	r0, #0
   1625c:      	beq	0x161b4 <wlxs_input_group_notify_key+0x84> @ imm = #-0xb0
   16260:      	cmp	r5, #0
   16264:      	beq	0x161b4 <wlxs_input_group_notify_key+0x84> @ imm = #-0xb8
   16268:      	mov	r0, r5
   1626c:      	bl	0xc4d0 <wl_resource_get_client@plt> @ imm = #-0x9da4
   16270:      	bl	0xca1c <wl_client_get_display@plt> @ imm = #-0x985c
   16274:      	bl	0xc560 <wl_display_get_serial@plt> @ imm = #-0x9d1c
   16278:      	ldr	r12, [r7, #0x3c]
   1627c:      	ldr	r3, [r7, #0x38]
   16280:      	mov	r1, #4
   16284:      	str	r12, [sp]
   16288:      	ldr	r9, [r7, #0x40]
   1628c:      	str	r9, [sp, #0x4]
   16290:      	mov	r2, r0
   16294:      	mov	r0, r5
   16298:      	ldr	r5, [r7, #0x44]
   1629c:      	str	r5, [sp, #0x8]
   162a0:      	bl	0xca40 <wl_resource_post_event@plt> @ imm = #-0x9868
   162a4:      	b	0x161b4 <wlxs_input_group_notify_key+0x84> @ imm = #-0xf8
   162a8:      	mov	r4, r3
   162ac:      	mov	r1, #0
   162b0:      	cmp	r8, #0
   162b4:      	bne	0x161fc <wlxs_input_group_notify_key+0xcc> @ imm = #-0xc0
   162b8:      	sub	r8, r0, #-1073741823
   162bc:      	ldr	r1, [r3, r8, lsl #2]
   162c0:      	str	r1, [r4]
   162c4:      	ldr	r0, [r7, #0x2c]
   162c8:      	sub	r3, r0, #4
   162cc:      	str	r3, [r7, #0x2c]
   162d0:      	add	sp, sp, #20
   162d4:      	pop	{r4, r5, r6, r7, r8, r9, pc}
   162d8:      	mov	r1, r0
   162dc:      	b	0x161fc <wlxs_input_group_notify_key+0xcc> @ imm = #-0xe8
   162e0:      	ldr	lr, [pc, #0x2c]         @ 0x16314 <wlxs_input_group_notify_key+0x1e4>
   162e4:      	mov	r2, #176
   162e8:      	ldr	r9, [pc, #0x28]         @ 0x16318 <wlxs_input_group_notify_key+0x1e8>
   162ec:      	ldr	r4, [pc, #0x28]         @ 0x1631c <wlxs_input_group_notify_key+0x1ec>
   162f0:      	add	r7, pc, lr
   162f4:      	add	r0, pc, r9
   162f8:      	add	r3, r7, #36
   162fc:      	add	r1, pc, r4
   16300:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x9c40
   16304:      	ldr	r6, [pc, #0x14]         @ 0x16320 <wlxs_input_group_notify_key+0x1f0>
   16308:      	mov	r1, #227
   1630c:      	add	r0, pc, r6
   16310:      	bl	0x1e97c <oom_abort>     @ imm = #0x8664
   16314:      	andeq	r11, r0, r4, asr r4
   16318:      	strheq	r9, [r0], -r4
   1631c:      	andeq	r11, r0, r8, lsl #9
   16320:      	andeq	r11, r0, r8, ror r4
   16324:      	mov	r0, #0
   16328:      	bx	lr
   1632c:      	mov	r0, r1
   16330:      	b	0xc614 <wl_resource_destroy@plt> @ imm = #-0x9d24
   16334:      	ldr	r3, [pc, #0xe0]         @ 0x1641c <wlxs_input_group_notify_key+0x2ec>
   16338:      	push	{r4, r5, r6, lr}
   1633c:      	mov	r4, r0
   16340:      	add	r2, pc, r3
   16344:      	sub	sp, sp, #16
   16348:      	add	r0, r0, #12
   1634c:      	str	r2, [r4, #0x50]
   16350:      	bl	0x13024 <wlxs_load_image+0x6bc> @ imm = #-0x3334
   16354:      	ldr	r12, [r4, #0x24]
   16358:      	cmp	r12, #0
   1635c:      	beq	0x16398 <wlxs_input_group_notify_key+0x268> @ imm = #0x34
   16360:      	ldr	r0, [r4, #0x28]
   16364:      	cmp	r0, #0
   16368:      	beq	0x163cc <wlxs_input_group_notify_key+0x29c> @ imm = #0x5c
   1636c:      	ldr	r6, [r4, #0x60]
   16370:      	mov	r1, #0
   16374:      	ldr	r5, [r4, #0x44]
   16378:      	ldr	lr, [r4, #0x48]
   1637c:      	ldr	r2, [r4, #0x4c]
   16380:      	ldr	r3, [r4, #0x8]
   16384:      	str	r12, [sp]
   16388:      	str	r6, [sp, #0x4]
   1638c:      	str	r5, [sp, #0x8]
   16390:      	str	lr, [sp, #0xc]
   16394:      	bl	0xca40 <wl_resource_post_event@plt> @ imm = #-0x995c
   16398:      	ldr	r4, [r4, #0x28]
   1639c:      	cmp	r4, #0
   163a0:      	beq	0x163cc <wlxs_input_group_notify_key+0x29c> @ imm = #0x24
   163a4:      	mov	r0, r4
   163a8:      	bl	0xc674 <wl_resource_get_user_data@plt> @ imm = #-0x9d3c
   163ac:      	cmp	r0, #0
   163b0:      	beq	0x16404 <wlxs_input_group_notify_key+0x2d4> @ imm = #0x4c
   163b4:      	add	r6, r0, #24
   163b8:      	mov	r1, r4
   163bc:      	mov	r0, r6
   163c0:      	bl	0x1d7e0 <wlxs_array_contains_ptr> @ imm = #0x7418
   163c4:      	cmp	r0, #0
   163c8:      	beq	0x163d4 <wlxs_input_group_notify_key+0x2a4> @ imm = #0x4
   163cc:      	add	sp, sp, #16
   163d0:      	pop	{r4, r5, r6, pc}
   163d4:      	mov	r0, r6
   163d8:      	mov	r1, #4
   163dc:      	bl	0xc77c <wl_array_add@plt> @ imm = #-0x9c68
   163e0:      	cmp	r0, #0
   163e4:      	beq	0x163f4 <wlxs_input_group_notify_key+0x2c4> @ imm = #0x8
   163e8:      	str	r4, [r0]
   163ec:      	add	sp, sp, #16
   163f0:      	pop	{r4, r5, r6, pc}
   163f4:      	mov	r0, r4
   163f8:      	add	sp, sp, #16
   163fc:      	pop	{r4, r5, r6, lr}
   16400:      	b	0xc9a4 <wl_resource_post_no_memory@plt> @ imm = #-0x9a64
   16404:      	ldr	r0, [pc, #0x14]         @ 0x16420 <wlxs_input_group_notify_key+0x2f0>
   16408:      	mov	r2, #140
   1640c:      	ldr	r1, [pc, #0x10]         @ 0x16424 <wlxs_input_group_notify_key+0x2f4>
   16410:      	add	r0, pc, r0
   16414:      	add	r1, pc, r1
   16418:      	bl	0x1ea54 <npe_abort>     @ imm = #0x8634
   1641c:      	ldrdeq	r5, r6, [r1], -r0
   16420:      	andeq	r11, r0, r0, ror #8
   16424:      	andeq	r11, r0, r12, ror r4
   16428:      	push	{r3, r4, r5, r6, r7, lr}
   1642c:      	mov	r6, r0
   16430:      	ldr	r3, [r0, #0xc]
   16434:      	mov	r4, r1
   16438:      	cmp	r3, #0
   1643c:      	beq	0x16518 <wlxs_input_group_notify_key+0x3e8> @ imm = #0xd4
   16440:      	add	r5, r0, #8
   16444:      	sub	r7, r3, #88
   16448:      	cmp	r5, r3
   1644c:      	beq	0x16484 <wlxs_input_group_notify_key+0x354> @ imm = #0x30
   16450:      	ldr	r2, [r3, #0x8]
   16454:      	cmp	r2, r1
   16458:      	bne	0x1646c <wlxs_input_group_notify_key+0x33c> @ imm = #0xc
   1645c:      	b	0x164ec <wlxs_input_group_notify_key+0x3bc> @ imm = #0x88
   16460:      	ldr	r12, [r3, #0x8]
   16464:      	cmp	r12, r4
   16468:      	beq	0x164f4 <wlxs_input_group_notify_key+0x3c4> @ imm = #0x84
   1646c:      	ldr	r3, [r3, #0x4]
   16470:      	cmp	r3, #0
   16474:      	beq	0x16500 <wlxs_input_group_notify_key+0x3d0> @ imm = #0x84
   16478:      	cmp	r5, r3
   1647c:      	sub	r0, r3, #88
   16480:      	bne	0x16460 <wlxs_input_group_notify_key+0x330> @ imm = #-0x28
   16484:      	ldr	r1, [pc, #0xa4]         @ 0x16530 <wlxs_input_group_notify_key+0x400>
   16488:      	mov	r0, #3
   1648c:      	ldr	r7, [pc, #0xa0]         @ 0x16534 <wlxs_input_group_notify_key+0x404>
   16490:      	mov	r2, r4
   16494:      	add	r1, pc, r1
   16498:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0x8400
   1649c:      	add	r2, pc, r7
   164a0:      	mov	r1, #100
   164a4:      	mov	r3, #224
   164a8:      	mov	r0, #1
   164ac:      	bl	0x1eb6c <wcalloc_real>  @ imm = #0x86b8
   164b0:      	mov	r1, r6
   164b4:      	str	r4, [r0, #0x60]
   164b8:      	mov	r7, r0
   164bc:      	bl	0x130a0 <wlxs_load_image+0x738> @ imm = #-0x3424
   164c0:      	ldr	r0, [r6, #0x14]
   164c4:      	cmp	r0, #0
   164c8:      	beq	0x164e0 <wlxs_input_group_notify_key+0x3b0> @ imm = #0x10
   164cc:      	ldr	r1, [r6, #0x10]
   164d0:      	cmp	r1, #0
   164d4:      	beq	0x164e0 <wlxs_input_group_notify_key+0x3b0> @ imm = #0x4
   164d8:      	bl	0x16f04 <wlxs_input_group_notify_touch_frame+0x2f8> @ imm = #0xa24
   164dc:      	str	r0, [r7, #0x30]
   164e0:      	mov	r0, r5
   164e4:      	add	r1, r7, #88
   164e8:      	bl	0xc86c <wl_list_insert@plt> @ imm = #-0x9c84
   164ec:      	mov	r0, r7
   164f0:      	pop	{r3, r4, r5, r6, r7, pc}
   164f4:      	mov	r7, r0
   164f8:      	mov	r0, r7
   164fc:      	pop	{r3, r4, r5, r6, r7, pc}
   16500:      	ldr	r4, [pc, #0x30]         @ 0x16538 <wlxs_input_group_notify_key+0x408>
   16504:      	mov	r2, #217
   16508:      	ldr	r5, [pc, #0x2c]         @ 0x1653c <wlxs_input_group_notify_key+0x40c>
   1650c:      	add	r0, pc, r4
   16510:      	add	r1, pc, r5
   16514:      	bl	0x1ea54 <npe_abort>     @ imm = #0x8538
   16518:      	ldr	r6, [pc, #0x20]         @ 0x16540 <wlxs_input_group_notify_key+0x410>
   1651c:      	mov	r2, #217
   16520:      	ldr	lr, [pc, #0x1c]         @ 0x16544 <wlxs_input_group_notify_key+0x414>
   16524:      	add	r0, pc, r6
   16528:      	add	r1, pc, lr
   1652c:      	bl	0x1ea54 <npe_abort>     @ imm = #0x8520
   16530:      	andeq	r11, r0, r12, lsr #8
   16534:      	strdeq	r11, r12, [r0], -r4
   16538:      	andeq	r11, r0, r4, lsr #7
   1653c:      	andeq	r11, r0, r0, lsl #7
   16540:      	andeq	r11, r0, r4, ror r3
   16544:      	andeq	r11, r0, r8, ror #6
   16548:      	push	{r4, lr}
   1654c:      	mov	r4, r0
   16550:      	add	r0, r0, #16
   16554:      	bl	0xc6d4 <wl_list_remove@plt> @ imm = #-0x9e88
   16558:      	mov	r0, r4
   1655c:      	bl	0xc674 <wl_resource_get_user_data@plt> @ imm = #-0x9ef0
   16560:      	cmp	r0, #0
   16564:      	beq	0x16578 <wlxs_input_group_notify_key+0x448> @ imm = #0xc
   16568:      	mov	r1, r4
   1656c:      	add	r0, r0, #24
   16570:      	pop	{r4, lr}
   16574:      	b	0x1d750 <wlxs_array_remove_ptr> @ imm = #0x71d4
   16578:      	ldr	r0, [pc, #0x10]         @ 0x16590 <wlxs_input_group_notify_key+0x460>
   1657c:      	mov	r2, #118
   16580:      	ldr	r1, [pc, #0xc]          @ 0x16594 <wlxs_input_group_notify_key+0x464>
   16584:      	add	r0, pc, r0
   16588:      	add	r1, pc, r1
   1658c:      	bl	0x1ea54 <npe_abort>     @ imm = #0x84c0
   16590:      	andeq	r11, r0, r12, ror #5
   16594:      	andeq	r11, r0, r8, lsl #6
   16598:      	push	{r4, lr}
   1659c:      	mov	r4, r0
   165a0:      	ldr	r0, [r0, #0x28]
   165a4:      	sub	sp, sp, #8
   165a8:      	cmp	r0, #0
   165ac:      	beq	0x165d8 <wlxs_input_group_notify_key+0x4a8> @ imm = #0x24
   165b0:      	bl	0xc4d0 <wl_resource_get_client@plt> @ imm = #-0xa0e8
   165b4:      	bl	0xca1c <wl_client_get_display@plt> @ imm = #-0x9ba0
   165b8:      	bl	0xc698 <wl_display_next_serial@plt> @ imm = #-0x9f28
   165bc:      	ldr	r12, [r4, #0x60]
   165c0:      	ldr	r3, [r4, #0x8]
   165c4:      	mov	r1, #1
   165c8:      	mov	r2, r0
   165cc:      	ldr	r0, [r4, #0x28]
   165d0:      	str	r12, [sp]
   165d4:      	bl	0xca40 <wl_resource_post_event@plt> @ imm = #-0x9b9c
   165d8:      	add	sp, sp, #8
   165dc:      	pop	{r4, pc}
   165e0:      	mov	r3, r0
   165e4:      	ldr	r0, [r0, #0x28]
   165e8:      	str	lr, [sp, #-0x4]!
   165ec:      	cmp	r0, #0
   165f0:      	sub	sp, sp, #12
   165f4:      	mov	r12, r1
   165f8:      	beq	0x16618 <wlxs_input_group_notify_key+0x4e8> @ imm = #0x18
   165fc:      	ldr	lr, [r3, #0x8]
   16600:      	mov	r1, #2
   16604:      	ldr	r3, [r3, #0x60]
   16608:      	str	r2, [sp, #0x4]
   1660c:      	str	r12, [sp]
   16610:      	mov	r2, lr
   16614:      	bl	0xca40 <wl_resource_post_event@plt> @ imm = #-0x9bdc
   16618:      	add	sp, sp, #12
   1661c:      	ldr	pc, [sp], #4
   16620:      	ldr	r3, [r0, #0xc]
   16624:      	push	{r4, r5, r6, lr}
   16628:      	cmp	r3, #0
   1662c:      	beq	0x1668c <wlxs_input_group_notify_key+0x55c> @ imm = #0x58
   16630:      	add	r5, r0, #8
   16634:      	sub	r4, r3, #88
   16638:      	cmp	r5, r3
   1663c:      	popeq	{r4, r5, r6, pc}
   16640:      	mov	r6, #0
   16644:      	ldr	r0, [r4, #0x30]
   16648:      	cmp	r0, #0
   1664c:      	beq	0x16658 <wlxs_input_group_notify_key+0x528> @ imm = #0x4
   16650:      	bl	0x170fc <wlxs_input_group_notify_touch_frame+0x4f0> @ imm = #0xaa4
   16654:      	str	r6, [r4, #0x30]
   16658:      	ldr	r0, [r4, #0x5c]
   1665c:      	cmp	r0, #0
   16660:      	beq	0x16674 <wlxs_input_group_notify_key+0x544> @ imm = #0xc
   16664:      	cmp	r5, r0
   16668:      	sub	r4, r0, #88
   1666c:      	bne	0x16644 <wlxs_input_group_notify_key+0x514> @ imm = #-0x30
   16670:      	pop	{r4, r5, r6, pc}
   16674:      	ldr	r1, [pc, #0x28]         @ 0x166a4 <wlxs_input_group_notify_key+0x574>
   16678:      	movw	r2, #0x173
   1667c:      	ldr	r4, [pc, #0x24]         @ 0x166a8 <wlxs_input_group_notify_key+0x578>
   16680:      	add	r0, pc, r1
   16684:      	add	r1, pc, r4
   16688:      	bl	0x1ea54 <npe_abort>     @ imm = #0x83c4
   1668c:      	ldr	r2, [pc, #0x18]         @ 0x166ac <wlxs_input_group_notify_key+0x57c>
   16690:      	ldr	r5, [pc, #0x18]         @ 0x166b0 <wlxs_input_group_notify_key+0x580>
   16694:      	add	r0, pc, r2
   16698:      	movw	r2, #0x173
   1669c:      	add	r1, pc, r5
   166a0:      	bl	0x1ea54 <npe_abort>     @ imm = #0x83ac
   166a4:      	andeq	r11, r0, r0, lsr r2
   166a8:      	andeq	r11, r0, r12, lsl #4
   166ac:      	andeq	r11, r0, r4, lsl #4
   166b0:      	strdeq	r11, r12, [r0], -r4
   166b4:      	ldr	r2, [pc, #0x2c]         @ 0x166e8 <wlxs_input_group_notify_key+0x5b8>
   166b8:      	mov	r1, #36
   166bc:      	push	{r4, lr}
   166c0:      	add	r2, pc, r2
   166c4:      	mov	r3, #87
   166c8:      	mov	r0, #1
   166cc:      	bl	0x1eb6c <wcalloc_real>  @ imm = #0x8498
   166d0:      	mov	r4, r0
   166d4:      	bl	0xc590 <wl_list_init@plt> @ imm = #-0xa14c
   166d8:      	add	r0, r4, #8
   166dc:      	bl	0xc590 <wl_list_init@plt> @ imm = #-0xa154
   166e0:      	mov	r0, r4
   166e4:      	pop	{r4, pc}
   166e8:      	ldrdeq	r11, r12, [r0], -r0
   166ec:      	push	{r4, r5, r6, r7, r8, lr}
   166f0:      	mov	r3, #0
   166f4:      	mov	r8, r0
   166f8:      	str	r3, [r0, #0x10]
   166fc:      	str	r3, [r0, #0x14]
   16700:      	bl	0x16620 <wlxs_input_group_notify_key+0x4f0> @ imm = #-0xe8
   16704:      	ldr	r5, [r8, #0xc]
   16708:      	cmp	r5, #0
   1670c:      	beq	0x167bc <wlxs_input_group_notify_key+0x68c> @ imm = #0xa8
   16710:      	ldr	r4, [r5, #0x4]
   16714:      	sub	r6, r5, #88
   16718:      	cmp	r4, #0
   1671c:      	beq	0x167a4 <wlxs_input_group_notify_key+0x674> @ imm = #0x80
   16720:      	add	r7, r8, #8
   16724:      	sub	r4, r4, #88
   16728:      	cmp	r5, r7
   1672c:      	bne	0x1673c <wlxs_input_group_notify_key+0x60c> @ imm = #0x8
   16730:      	b	0x16770 <wlxs_input_group_notify_key+0x640> @ imm = #0x38
   16734:      	mov	r6, r4
   16738:      	mov	r4, r1
   1673c:      	mov	r0, r6
   16740:      	bl	0x130e0 <wlxs_load_image+0x778> @ imm = #-0x3668
   16744:      	mov	r0, r5
   16748:      	bl	0xc6d4 <wl_list_remove@plt> @ imm = #-0xa07c
   1674c:      	mov	r0, r6
   16750:      	bl	0xc728 <free@plt>       @ imm = #-0xa030
   16754:      	ldr	r0, [r4, #0x5c]
   16758:      	cmp	r0, #0
   1675c:      	beq	0x1678c <wlxs_input_group_notify_key+0x65c> @ imm = #0x28
   16760:      	add	r5, r4, #88
   16764:      	sub	r1, r0, #88
   16768:      	cmp	r5, r7
   1676c:      	bne	0x16734 <wlxs_input_group_notify_key+0x604> @ imm = #-0x40
   16770:      	mov	r0, r8
   16774:      	bl	0x1d570 <wlxs_unlink_list> @ imm = #0x6df4
   16778:      	add	r0, r8, #24
   1677c:      	bl	0xc65c <wl_array_release@plt> @ imm = #-0xa128
   16780:      	mov	r0, r8
   16784:      	pop	{r4, r5, r6, r7, r8, lr}
   16788:      	b	0xc728 <free@plt>       @ imm = #-0xa068
   1678c:      	ldr	r2, [pc, #0x40]         @ 0x167d4 <wlxs_input_group_notify_key+0x6a4>
   16790:      	ldr	r12, [pc, #0x40]        @ 0x167d8 <wlxs_input_group_notify_key+0x6a8>
   16794:      	add	r0, pc, r2
   16798:      	mov	r2, #99
   1679c:      	add	r1, pc, r12
   167a0:      	bl	0x1ea54 <npe_abort>     @ imm = #0x82ac
   167a4:      	ldr	lr, [pc, #0x30]         @ 0x167dc <wlxs_input_group_notify_key+0x6ac>
   167a8:      	mov	r2, #99
   167ac:      	ldr	r8, [pc, #0x2c]         @ 0x167e0 <wlxs_input_group_notify_key+0x6b0>
   167b0:      	add	r0, pc, lr
   167b4:      	add	r1, pc, r8
   167b8:      	bl	0x1ea54 <npe_abort>     @ imm = #0x8294
   167bc:      	ldr	r3, [pc, #0x20]         @ 0x167e4 <wlxs_input_group_notify_key+0x6b4>
   167c0:      	mov	r2, #99
   167c4:      	ldr	r7, [pc, #0x1c]         @ 0x167e8 <wlxs_input_group_notify_key+0x6b8>
   167c8:      	add	r0, pc, r3
   167cc:      	add	r1, pc, r7
   167d0:      	bl	0x1ea54 <npe_abort>     @ imm = #0x827c
   167d4:      	andeq	r11, r0, r12, lsl r1
   167d8:      	strdeq	r11, r12, [r0], -r4
   167dc:      	andeq	r11, r0, r4, lsr #2
   167e0:      	ldrdeq	r11, r12, [r0], -r12
   167e4:      	ldrdeq	r11, r12, [r0], -r0
   167e8:      	andeq	r11, r0, r4, asr #1
   167ec:      	ldr	r12, [pc, #0x144]       @ 0x16938 <wlxs_input_group_notify_key+0x808>
   167f0:      	push	{r4, r5, r6, r7, r8, r9, r10, lr}
   167f4:      	add	r4, pc, r12
   167f8:      	ldr	lr, [pc, #0x13c]        @ 0x1693c <wlxs_input_group_notify_key+0x80c>
   167fc:      	sub	sp, sp, #16
   16800:      	mov	r7, r1
   16804:      	mov	r6, r0
   16808:      	mov	r0, r1
   1680c:      	mov	r1, r4
   16810:      	ldr	r1, [r4, lr]
   16814:      	bl	0xc824 <wl_resource_create@plt> @ imm = #-0x9ff8
   16818:      	subs	r8, r0, #0
   1681c:      	beq	0x168f8 <wlxs_input_group_notify_key+0x7c8> @ imm = #0xd4
   16820:      	ldr	r1, [pc, #0x118]        @ 0x16940 <wlxs_input_group_notify_key+0x810>
   16824:      	mov	r2, r6
   16828:      	ldr	r3, [pc, #0x114]        @ 0x16944 <wlxs_input_group_notify_key+0x814>
   1682c:      	add	r9, pc, r1
   16830:      	add	r3, pc, r3
   16834:      	add	r1, r9, #12
   16838:      	bl	0xc74c <wl_resource_set_implementation@plt> @ imm = #-0xa0f4
   1683c:      	ldr	r0, [r6]
   16840:      	add	r1, r8, #16
   16844:      	bl	0xc86c <wl_list_insert@plt> @ imm = #-0x9fe0
   16848:      	ldr	r0, [r6, #0xc]
   1684c:      	cmp	r0, #0
   16850:      	beq	0x16920 <wlxs_input_group_notify_key+0x7f0> @ imm = #0xc8
   16854:      	add	r6, r6, #8
   16858:      	sub	r4, r0, #88
   1685c:      	cmp	r6, r0
   16860:      	beq	0x16900 <wlxs_input_group_notify_key+0x7d0> @ imm = #0x98
   16864:      	add	r10, sp, #8
   16868:      	add	r9, sp, #12
   1686c:      	b	0x16888 <wlxs_input_group_notify_key+0x758> @ imm = #0x14
   16870:      	ldr	r2, [r4, #0x5c]
   16874:      	cmp	r2, #0
   16878:      	beq	0x16908 <wlxs_input_group_notify_key+0x7d8> @ imm = #0x88
   1687c:      	cmp	r6, r2
   16880:      	sub	r4, r2, #88
   16884:      	beq	0x16900 <wlxs_input_group_notify_key+0x7d0> @ imm = #0x74
   16888:      	ldr	r5, [r4, #0x24]
   1688c:      	cmp	r5, #0
   16890:      	beq	0x16870 <wlxs_input_group_notify_key+0x740> @ imm = #-0x28
   16894:      	mov	r0, r5
   16898:      	bl	0xc4d0 <wl_resource_get_client@plt> @ imm = #-0xa3d0
   1689c:      	cmp	r7, r0
   168a0:      	bne	0x16870 <wlxs_input_group_notify_key+0x740> @ imm = #-0x38
   168a4:      	mov	r1, r5
   168a8:      	mov	r0, r4
   168ac:      	bl	0x16334 <wlxs_input_group_notify_key+0x204> @ imm = #-0x580
   168b0:      	ldr	r12, [r4]
   168b4:      	ldr	r3, [r4, #0x4]
   168b8:      	mov	r0, r4
   168bc:      	mov	r1, r10
   168c0:      	mov	r2, r9
   168c4:      	str	r12, [sp, #0x8]
   168c8:      	str	r3, [sp, #0xc]
   168cc:      	bl	0x131b0 <wlxs_load_image+0x848> @ imm = #-0x3724
   168d0:      	ldr	lr, [sp, #0x8]
   168d4:      	mov	r0, r8
   168d8:      	ldr	r5, [sp, #0xc]
   168dc:      	mov	r1, #2
   168e0:      	ldr	r2, [r4, #0x8]
   168e4:      	ldr	r3, [r4, #0x60]
   168e8:      	str	lr, [sp]
   168ec:      	str	r5, [sp, #0x4]
   168f0:      	bl	0xca40 <wl_resource_post_event@plt> @ imm = #-0x9eb8
   168f4:      	b	0x16870 <wlxs_input_group_notify_key+0x740> @ imm = #-0x8c
   168f8:      	mov	r0, r7
   168fc:      	bl	0xc4f4 <wl_client_post_no_memory@plt> @ imm = #-0xa410
   16900:      	add	sp, sp, #16
   16904:      	pop	{r4, r5, r6, r7, r8, r9, r10, pc}
   16908:      	ldr	r7, [pc, #0x38]         @ 0x16948 <wlxs_input_group_notify_key+0x818>
   1690c:      	mov	r2, #178
   16910:      	ldr	r8, [pc, #0x34]         @ 0x1694c <wlxs_input_group_notify_key+0x81c>
   16914:      	add	r0, pc, r7
   16918:      	add	r1, pc, r8
   1691c:      	bl	0x1ea54 <npe_abort>     @ imm = #0x8130
   16920:      	ldr	r1, [pc, #0x28]         @ 0x16950 <wlxs_input_group_notify_key+0x820>
   16924:      	mov	r2, #178
   16928:      	ldr	r6, [pc, #0x24]         @ 0x16954 <wlxs_input_group_notify_key+0x824>
   1692c:      	add	r0, pc, r1
   16930:      	add	r1, pc, r6
   16934:      	bl	0x1ea54 <npe_abort>     @ imm = #0x8118
   16938:      	andeq	r5, r1, r0, lsr r2
   1693c:      	andeq	r0, r0, r12, lsr r2
   16940:      	andeq	r5, r1, r4, ror #11
   16944:      	<unknown>
   16948:      	muleq	r0, r12, pc
   1694c:      	andeq	r10, r0, r8, ror pc
   16950:      	andeq	r10, r0, r12, ror #30
   16954:      	andeq	r10, r0, r0, ror #30
   16958:      	push	{r3, lr}
   1695c:      	ldr	r3, [r0, #0xc]
   16960:      	cmp	r3, #0
   16964:      	beq	0x169bc <wlxs_input_group_notify_key+0x88c> @ imm = #0x50
   16968:      	add	r12, r0, #8
   1696c:      	sub	r0, r3, #88
   16970:      	cmp	r12, r3
   16974:      	beq	0x1699c <wlxs_input_group_notify_key+0x86c> @ imm = #0x20
   16978:      	ldr	r2, [r3, #-0xc]
   1697c:      	cmp	r2, r1
   16980:      	popeq	{r3, pc}
   16984:      	ldr	r3, [r3, #0x4]
   16988:      	cmp	r3, #0
   1698c:      	beq	0x169a4 <wlxs_input_group_notify_key+0x874> @ imm = #0x10
   16990:      	cmp	r12, r3
   16994:      	sub	r0, r3, #88
   16998:      	bne	0x16978 <wlxs_input_group_notify_key+0x848> @ imm = #-0x28
   1699c:      	mov	r0, #0
   169a0:      	pop	{r3, pc}
   169a4:      	ldr	r0, [pc, #0x28]         @ 0x169d4 <wlxs_input_group_notify_key+0x8a4>
   169a8:      	mov	r2, #202
   169ac:      	ldr	r1, [pc, #0x24]         @ 0x169d8 <wlxs_input_group_notify_key+0x8a8>
   169b0:      	add	r0, pc, r0
   169b4:      	add	r1, pc, r1
   169b8:      	bl	0x1ea54 <npe_abort>     @ imm = #0x8094
   169bc:      	ldr	lr, [pc, #0x18]         @ 0x169dc <wlxs_input_group_notify_key+0x8ac>
   169c0:      	mov	r2, #202
   169c4:      	ldr	r12, [pc, #0x14]        @ 0x169e0 <wlxs_input_group_notify_key+0x8b0>
   169c8:      	add	r0, pc, lr
   169cc:      	add	r1, pc, r12
   169d0:      	bl	0x1ea54 <npe_abort>     @ imm = #0x807c
   169d4:      	andeq	r10, r0, r0, lsl #30
   169d8:      	ldrdeq	r10, r11, [r0], -r12
   169dc:      	ldrdeq	r10, r11, [r0], -r0
   169e0:      	andeq	r10, r0, r4, asr #29

000169e4 <wlxs_input_group_notify_touch_position>:
   169e4:      	push	{r4, r5, r6, r7, lr}
   169e8:      	subs	r4, r0, #0
   169ec:      	sub	sp, sp, #12
   169f0:      	mov	r7, r1
   169f4:      	mov	r6, r3
   169f8:      	ldr	r5, [sp, #0x20]
   169fc:      	beq	0x16a64 <wlxs_input_group_notify_touch_position+0x80> @ imm = #0x60
   16a00:      	ldr	r0, [r4, #0x10]
   16a04:      	cmp	r0, #0
   16a08:      	beq	0x16a3c <wlxs_input_group_notify_touch_position+0x58> @ imm = #0x2c
   16a0c:      	mov	r1, r2
   16a10:      	bl	0x16428 <wlxs_input_group_notify_key+0x2f8> @ imm = #-0x5f0
   16a14:      	ldr	r3, [r0, #0x50]
   16a18:      	cmp	r3, #0
   16a1c:      	beq	0x16a44 <wlxs_input_group_notify_touch_position+0x60> @ imm = #0x20
   16a20:      	ldr	r1, [r4, #0x14]
   16a24:      	mov	lr, #0
   16a28:      	mov	r2, r7
   16a2c:      	str	r5, [sp]
   16a30:      	mov	r3, r6
   16a34:      	str	lr, [sp, #0x4]
   16a38:      	bl	0x1337c <wlxs_load_image+0xa14> @ imm = #-0x36c4
   16a3c:      	add	sp, sp, #12
   16a40:      	pop	{r4, r5, r6, r7, pc}
   16a44:      	ldr	r0, [r0, #0x30]
   16a48:      	cmp	r0, #0
   16a4c:      	beq	0x16a3c <wlxs_input_group_notify_touch_position+0x58> @ imm = #-0x18
   16a50:      	mov	r1, r6
   16a54:      	mov	r2, r5
   16a58:      	add	sp, sp, #12
   16a5c:      	pop	{r4, r5, r6, r7, lr}
   16a60:      	b	0x16fec <wlxs_input_group_notify_touch_frame+0x3e0> @ imm = #0x584
   16a64:      	ldr	r0, [pc, #0x18]         @ 0x16a84 <wlxs_input_group_notify_touch_position+0xa0>
   16a68:      	mov	r2, #241
   16a6c:      	ldr	r1, [pc, #0x14]         @ 0x16a88 <wlxs_input_group_notify_touch_position+0xa4>
   16a70:      	ldr	r4, [pc, #0x14]         @ 0x16a8c <wlxs_input_group_notify_touch_position+0xa8>
   16a74:      	add	r0, pc, r0
   16a78:      	add	r1, pc, r1
   16a7c:      	add	r3, pc, r4
   16a80:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xa3c0
   16a84:      	andeq	r9, r0, r4, lsr r8
   16a88:      	andeq	r10, r0, r8, lsl lr
   16a8c:      	andeq	r10, r0, r0, ror #26

00016a90 <wlxs_input_group_notify_touch>:
   16a90:      	push	{r4, r5, r6, r7, r8, lr}
   16a94:      	subs	r4, r0, #0
   16a98:      	sub	sp, sp, #24
   16a9c:      	mov	r8, r1
   16aa0:      	mov	r7, r3
   16aa4:      	ldrb	r6, [sp, #0x34]
   16aa8:      	beq	0x16bdc <wlxs_input_group_notify_touch+0x14c> @ imm = #0x12c
   16aac:      	ldr	r0, [r4, #0x10]
   16ab0:      	cmp	r0, #0
   16ab4:      	beq	0x16b1c <wlxs_input_group_notify_touch+0x8c> @ imm = #0x60
   16ab8:      	mov	r1, r2
   16abc:      	bl	0x16428 <wlxs_input_group_notify_key+0x2f8> @ imm = #-0x69c
   16ac0:      	ldr	r12, [r0, #0x50]
   16ac4:      	mov	r5, r0
   16ac8:      	cmp	r12, #0
   16acc:      	beq	0x16b44 <wlxs_input_group_notify_touch+0xb4> @ imm = #0x70
   16ad0:      	cmp	r6, #0
   16ad4:      	beq	0x16b24 <wlxs_input_group_notify_touch+0x94> @ imm = #0x48
   16ad8:      	ldr	r12, [sp, #0x30]
   16adc:      	mov	lr, #1
   16ae0:      	ldr	r1, [r4, #0x14]
   16ae4:      	mov	r2, r8
   16ae8:      	mov	r3, r7
   16aec:      	str	lr, [sp, #0x4]
   16af0:      	str	r12, [sp]
   16af4:      	bl	0x1337c <wlxs_load_image+0xa14> @ imm = #-0x3780
   16af8:      	ldr	r0, [r5, #0x30]
   16afc:      	cmp	r0, #0
   16b00:      	beq	0x16b1c <wlxs_input_group_notify_touch+0x8c> @ imm = #0x14
   16b04:      	mov	r1, r7
   16b08:      	ldr	r2, [sp, #0x30]
   16b0c:      	bl	0x16fec <wlxs_input_group_notify_touch_frame+0x3e0> @ imm = #0x4d8
   16b10:      	ldr	r0, [r5, #0x30]
   16b14:      	mov	r1, #255
   16b18:      	bl	0x170ac <wlxs_input_group_notify_touch_frame+0x4a0> @ imm = #0x58c
   16b1c:      	add	sp, sp, #24
   16b20:      	pop	{r4, r5, r6, r7, r8, pc}
   16b24:      	ldr	r4, [r12, #0x8]
   16b28:      	blx	r4
   16b2c:      	str	r6, [r5, #0x50]
   16b30:      	ldr	r0, [r5, #0x30]
   16b34:      	cmp	r0, #0
   16b38:      	movne	r1, #128
   16b3c:      	bne	0x16b18 <wlxs_input_group_notify_touch+0x88> @ imm = #-0x2c
   16b40:      	b	0x16b1c <wlxs_input_group_notify_touch+0x8c> @ imm = #-0x2c
   16b44:      	cmp	r6, #0
   16b48:      	beq	0x16b30 <wlxs_input_group_notify_touch+0xa0> @ imm = #-0x20
   16b4c:      	ldr	lr, [sp, #0x30]
   16b50:      	add	r1, sp, #12
   16b54:      	ldr	r0, [r4, #0x14]
   16b58:      	add	r2, sp, #16
   16b5c:      	add	r3, sp, #20
   16b60:      	str	r7, [sp, #0xc]
   16b64:      	str	lr, [sp, #0x10]
   16b68:      	str	r12, [sp, #0x14]
   16b6c:      	bl	0x104bc <wlxs_pick_surface> @ imm = #-0x66b8
   16b70:      	subs	r6, r0, #0
   16b74:      	beq	0x16af8 <wlxs_input_group_notify_touch+0x68> @ imm = #-0x84
   16b78:      	ldr	r3, [r6]
   16b7c:      	cmp	r3, #0
   16b80:      	beq	0x16af8 <wlxs_input_group_notify_touch+0x68> @ imm = #-0x90
   16b84:      	mov	r0, r5
   16b88:      	ldr	r1, [sp, #0x14]
   16b8c:      	bl	0x13340 <wlxs_load_image+0x9d8> @ imm = #-0x3854
   16b90:      	ldr	r0, [r4, #0x14]
   16b94:      	ldr	r1, [sp, #0xc]
   16b98:      	ldr	r2, [sp, #0x10]
   16b9c:      	str	r8, [r5, #0x8]
   16ba0:      	str	r1, [r5, #0x44]
   16ba4:      	str	r2, [r5, #0x48]
   16ba8:      	ldr	r0, [r0]
   16bac:      	bl	0xc698 <wl_display_next_serial@plt> @ imm = #-0xa51c
   16bb0:      	ldr	r1, [r6]
   16bb4:      	str	r0, [r5, #0x4c]
   16bb8:      	mov	r0, r5
   16bbc:      	bl	0x16334 <wlxs_input_group_notify_key+0x204> @ imm = #-0x890
   16bc0:      	ldrb	r8, [r4, #0x51]
   16bc4:      	cmp	r8, #0
   16bc8:      	beq	0x16af8 <wlxs_input_group_notify_touch+0x68> @ imm = #-0xd8
   16bcc:      	mov	r0, r4
   16bd0:      	ldr	r1, [r6]
   16bd4:      	bl	0x16090 <wlxs_input_group_set_keyboard_focus> @ imm = #-0xb4c
   16bd8:      	b	0x16af8 <wlxs_input_group_notify_touch+0x68> @ imm = #-0xe8
   16bdc:      	ldr	r7, [pc, #0x1c]         @ 0x16c00 <wlxs_input_group_notify_touch+0x170>
   16be0:      	mov	r2, #260
   16be4:      	ldr	r6, [pc, #0x18]         @ 0x16c04 <wlxs_input_group_notify_touch+0x174>
   16be8:      	ldr	r1, [pc, #0x18]         @ 0x16c08 <wlxs_input_group_notify_touch+0x178>
   16bec:      	add	r5, pc, r7
   16bf0:      	add	r0, pc, r6
   16bf4:      	add	r3, r5, #40
   16bf8:      	add	r1, pc, r1
   16bfc:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xa53c
   16c00:      	strdeq	r10, r11, [r0], -r0
   16c04:      	strheq	r9, [r0], -r8
   16c08:      	muleq	r0, r8, r12

00016c0c <wlxs_input_group_notify_touch_frame>:
   16c0c:      	cmp	r0, #0
   16c10:      	push	{r4, r5, r6, r7, r8, lr}
   16c14:      	beq	0x16d38 <wlxs_input_group_notify_touch_frame+0x12c> @ imm = #0x11c
   16c18:      	ldr	r8, [r0, #0x10]
   16c1c:      	cmp	r8, #0
   16c20:      	popeq	{r4, r5, r6, r7, r8, pc}
   16c24:      	ldr	r7, [r8, #0x4]
   16c28:      	cmp	r7, #0
   16c2c:      	beq	0x16d5c <wlxs_input_group_notify_touch_frame+0x150> @ imm = #0x128
   16c30:      	cmp	r7, r8
   16c34:      	popeq	{r4, r5, r6, r7, r8, pc}
   16c38:      	add	r4, r8, #8
   16c3c:      	add	r5, r8, #24
   16c40:      	mov	r0, r7
   16c44:      	bl	0xc830 <wl_resource_from_link@plt> @ imm = #-0xa41c
   16c48:      	ldr	r2, [r8, #0xc]
   16c4c:      	cmp	r2, #0
   16c50:      	bne	0x16c7c <wlxs_input_group_notify_touch_frame+0x70> @ imm = #0x24
   16c54:      	b	0x16d20 <wlxs_input_group_notify_touch_frame+0x114> @ imm = #0xc4
   16c58:      	ldr	r1, [r3, #0x50]
   16c5c:      	cmp	r1, #0
   16c60:      	beq	0x16c70 <wlxs_input_group_notify_touch_frame+0x64> @ imm = #0x8
   16c64:      	ldr	r12, [r3, #0x28]
   16c68:      	cmp	r12, r0
   16c6c:      	beq	0x16ce4 <wlxs_input_group_notify_touch_frame+0xd8> @ imm = #0x70
   16c70:      	ldr	r2, [r3, #0x5c]
   16c74:      	cmp	r2, #0
   16c78:      	beq	0x16d08 <wlxs_input_group_notify_touch_frame+0xfc> @ imm = #0x88
   16c7c:      	cmp	r4, r2
   16c80:      	sub	r3, r2, #88
   16c84:      	bne	0x16c58 <wlxs_input_group_notify_touch_frame+0x4c> @ imm = #-0x34
   16c88:      	ldr	r6, [r8, #0x20]
   16c8c:      	ldr	r1, [r8, #0x18]
   16c90:      	add	r12, r6, r1
   16c94:      	cmp	r12, r6
   16c98:      	bls	0x16ccc <wlxs_input_group_notify_touch_frame+0xc0> @ imm = #0x2c
   16c9c:      	ldr	r2, [r6]
   16ca0:      	cmp	r2, r0
   16ca4:      	beq	0x16cf0 <wlxs_input_group_notify_touch_frame+0xe4> @ imm = #0x44
   16ca8:      	add	lr, r6, #4
   16cac:      	b	0x16cc0 <wlxs_input_group_notify_touch_frame+0xb4> @ imm = #0xc
   16cb0:      	ldr	r3, [r6]
   16cb4:      	add	lr, lr, #4
   16cb8:      	cmp	r3, r0
   16cbc:      	beq	0x16cf0 <wlxs_input_group_notify_touch_frame+0xe4> @ imm = #0x2c
   16cc0:      	cmp	r12, lr
   16cc4:      	mov	r6, lr
   16cc8:      	bhi	0x16cb0 <wlxs_input_group_notify_touch_frame+0xa4> @ imm = #-0x20
   16ccc:      	ldr	r7, [r7, #0x4]
   16cd0:      	cmp	r7, #0
   16cd4:      	beq	0x16d5c <wlxs_input_group_notify_touch_frame+0x150> @ imm = #0x80
   16cd8:      	cmp	r7, r8
   16cdc:      	bne	0x16c40 <wlxs_input_group_notify_touch_frame+0x34> @ imm = #-0xa4
   16ce0:      	pop	{r4, r5, r6, r7, r8, pc}
   16ce4:      	mov	r1, #3
   16ce8:      	bl	0xca40 <wl_resource_post_event@plt> @ imm = #-0xa2b0
   16cec:      	b	0x16ccc <wlxs_input_group_notify_touch_frame+0xc0> @ imm = #-0x28
   16cf0:      	mov	r1, #3
   16cf4:      	bl	0xca40 <wl_resource_post_event@plt> @ imm = #-0xa2bc
   16cf8:      	mov	r0, r5
   16cfc:      	ldr	r1, [r6]
   16d00:      	bl	0x1d750 <wlxs_array_remove_ptr> @ imm = #0x6a48
   16d04:      	b	0x16ccc <wlxs_input_group_notify_touch_frame+0xc0> @ imm = #-0x40
   16d08:      	ldr	r0, [pc, #0x64]         @ 0x16d74 <wlxs_input_group_notify_touch_frame+0x168>
   16d0c:      	movw	r2, #0x145
   16d10:      	ldr	r4, [pc, #0x60]         @ 0x16d78 <wlxs_input_group_notify_touch_frame+0x16c>
   16d14:      	add	r0, pc, r0
   16d18:      	add	r1, pc, r4
   16d1c:      	bl	0x1ea54 <npe_abort>     @ imm = #0x7d30
   16d20:      	ldr	r5, [pc, #0x54]         @ 0x16d7c <wlxs_input_group_notify_touch_frame+0x170>
   16d24:      	movw	r2, #0x145
   16d28:      	ldr	r6, [pc, #0x50]         @ 0x16d80 <wlxs_input_group_notify_touch_frame+0x174>
   16d2c:      	add	r0, pc, r5
   16d30:      	add	r1, pc, r6
   16d34:      	bl	0x1ea54 <npe_abort>     @ imm = #0x7d18
   16d38:      	ldr	lr, [pc, #0x44]         @ 0x16d84 <wlxs_input_group_notify_touch_frame+0x178>
   16d3c:      	mov	r2, #312
   16d40:      	ldr	r1, [pc, #0x40]         @ 0x16d88 <wlxs_input_group_notify_touch_frame+0x17c>
   16d44:      	ldr	r12, [pc, #0x40]        @ 0x16d8c <wlxs_input_group_notify_touch_frame+0x180>
   16d48:      	add	r3, pc, lr
   16d4c:      	add	r0, pc, r1
   16d50:      	add	r3, r3, #72
   16d54:      	add	r1, pc, r12
   16d58:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xa698
   16d5c:      	ldr	r7, [pc, #0x2c]         @ 0x16d90 <wlxs_input_group_notify_touch_frame+0x184>
   16d60:      	movw	r2, #0x13e
   16d64:      	ldr	r8, [pc, #0x28]         @ 0x16d94 <wlxs_input_group_notify_touch_frame+0x188>
   16d68:      	add	r0, pc, r7
   16d6c:      	add	r1, pc, r8
   16d70:      	bl	0x1ea54 <npe_abort>     @ imm = #0x7cdc
   16d74:      	muleq	r0, r12, r11
   16d78:      	andeq	r10, r0, r8, ror r11
   16d7c:      	andeq	r10, r0, r12, ror #22
   16d80:      	andeq	r10, r0, r0, ror #22
   16d84:      	muleq	r0, r4, r10
   16d88:      	andeq	r9, r0, r12, asr r5
   16d8c:      	andeq	r10, r0, r12, lsr r11
   16d90:      	andeq	r10, r0, r12, asr r2
   16d94:      	andeq	r10, r0, r4, lsr #22
   16d98:      	ldr	r3, [r0, #0x10]
   16d9c:      	push	{r4, r5, r6, r7, r8, lr}
   16da0:      	cmp	r3, #0
   16da4:      	mov	r5, r0
   16da8:      	mov	r8, r1
   16dac:      	bne	0x16e80 <wlxs_input_group_notify_touch_frame+0x274> @ imm = #0xcc
   16db0:      	mov	r0, r1
   16db4:      	mov	r1, #2
   16db8:      	bl	0x102e8 <wlxs_compositor_get_views_table+0xd30> @ imm = #-0x6ad8
   16dbc:      	str	r8, [r5, #0x14]
   16dc0:      	cmp	r0, #0
   16dc4:      	mov	r6, r0
   16dc8:      	str	r0, [r5, #0x10]
   16dcc:      	beq	0x16e38 <wlxs_input_group_notify_touch_frame+0x22c> @ imm = #0x64
   16dd0:      	ldr	r1, [r5, #0xc]
   16dd4:      	cmp	r1, #0
   16dd8:      	beq	0x16ea4 <wlxs_input_group_notify_touch_frame+0x298> @ imm = #0xc4
   16ddc:      	add	r7, r5, #8
   16de0:      	sub	r4, r1, #88
   16de4:      	cmp	r7, r1
   16de8:      	popeq	{r4, r5, r6, r7, r8, pc}
   16dec:      	ldr	r2, [r1, #-0x28]
   16df0:      	cmp	r2, #0
   16df4:      	moveq	r0, r8
   16df8:      	beq	0x16e10 <wlxs_input_group_notify_touch_frame+0x204> @ imm = #0x10
   16dfc:      	b	0x16e44 <wlxs_input_group_notify_touch_frame+0x238> @ imm = #0x40
   16e00:      	ldr	r0, [r12, #-0x28]
   16e04:      	cmp	r0, #0
   16e08:      	bne	0x16e44 <wlxs_input_group_notify_touch_frame+0x238> @ imm = #0x34
   16e0c:      	ldr	r0, [r5, #0x14]
   16e10:      	mov	r1, r6
   16e14:      	bl	0x16f04 <wlxs_input_group_notify_touch_frame+0x2f8> @ imm = #0xe8
   16e18:      	ldr	r12, [r4, #0x5c]
   16e1c:      	cmp	r12, #0
   16e20:      	str	r0, [r4, #0x30]
   16e24:      	beq	0x16e68 <wlxs_input_group_notify_touch_frame+0x25c> @ imm = #0x3c
   16e28:      	cmp	r7, r12
   16e2c:      	sub	r4, r12, #88
   16e30:      	bne	0x16e00 <wlxs_input_group_notify_touch_frame+0x1f4> @ imm = #-0x38
   16e34:      	pop	{r4, r5, r6, r7, r8, pc}
   16e38:      	mov	r0, r5
   16e3c:      	pop	{r4, r5, r6, r7, r8, lr}
   16e40:      	b	0x16620 <wlxs_input_group_notify_key+0x4f0> @ imm = #-0x828
   16e44:      	ldr	r6, [pc, #0x70]         @ 0x16ebc <wlxs_input_group_notify_touch_frame+0x2b0>
   16e48:      	movw	r2, #0x16d
   16e4c:      	ldr	r8, [pc, #0x6c]         @ 0x16ec0 <wlxs_input_group_notify_touch_frame+0x2b4>
   16e50:      	ldr	lr, [pc, #0x6c]         @ 0x16ec4 <wlxs_input_group_notify_touch_frame+0x2b8>
   16e54:      	add	r7, pc, r6
   16e58:      	add	r0, pc, r8
   16e5c:      	add	r3, r7, #128
   16e60:      	add	r1, pc, lr
   16e64:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xa7a4
   16e68:      	ldr	r4, [pc, #0x58]         @ 0x16ec8 <wlxs_input_group_notify_touch_frame+0x2bc>
   16e6c:      	movw	r2, #0x16b
   16e70:      	ldr	r5, [pc, #0x54]         @ 0x16ecc <wlxs_input_group_notify_touch_frame+0x2c0>
   16e74:      	add	r0, pc, r4
   16e78:      	add	r1, pc, r5
   16e7c:      	bl	0x1ea54 <npe_abort>     @ imm = #0x7bd0
   16e80:      	ldr	r2, [pc, #0x48]         @ 0x16ed0 <wlxs_input_group_notify_touch_frame+0x2c4>
   16e84:      	ldr	r0, [pc, #0x48]         @ 0x16ed4 <wlxs_input_group_notify_touch_frame+0x2c8>
   16e88:      	ldr	r4, [pc, #0x48]         @ 0x16ed8 <wlxs_input_group_notify_touch_frame+0x2cc>
   16e8c:      	add	r12, pc, r2
   16e90:      	add	r0, pc, r0
   16e94:      	mov	r2, #384
   16e98:      	add	r3, r12, #108
   16e9c:      	add	r1, pc, r4
   16ea0:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xa7e0
   16ea4:      	ldr	r3, [pc, #0x30]         @ 0x16edc <wlxs_input_group_notify_touch_frame+0x2d0>
   16ea8:      	movw	r2, #0x16b
   16eac:      	ldr	r1, [pc, #0x2c]         @ 0x16ee0 <wlxs_input_group_notify_touch_frame+0x2d4>
   16eb0:      	add	r0, pc, r3
   16eb4:      	add	r1, pc, r1
   16eb8:      	bl	0x1ea54 <npe_abort>     @ imm = #0x7b94
   16ebc:      	andeq	r10, r0, r8, lsl #19
   16ec0:      	andeq	r10, r0, r8, lsr #21
   16ec4:      	andeq	r10, r0, r0, lsr r10
   16ec8:      	andeq	r10, r0, r12, lsr r10
   16ecc:      	andeq	r10, r0, r8, lsl r10
   16ed0:      	andeq	r10, r0, r0, asr r9
   16ed4:      	andeq	r10, r0, r4, asr r10
   16ed8:      	strdeq	r10, r11, [r0], -r4
   16edc:      	andeq	r10, r0, r8, ror #19
   16ee0:      	ldrdeq	r10, r11, [r0], -r12
   16ee4:      	mov	r2, #0
   16ee8:      	str	r2, [r0, #0x10]
   16eec:      	str	r2, [r0, #0x14]
   16ef0:      	b	0x16620 <wlxs_input_group_notify_key+0x4f0> @ imm = #-0x8d8
   16ef4:      	ldr	r0, [r0, #0x10]
   16ef8:      	adds	r0, r0, #0
   16efc:      	movne	r0, #1
   16f00:      	bx	lr
   16f04:      	push	{r3, r4, r5, r6, r7, lr}
   16f08:      	mov	r5, r1
   16f0c:      	ldr	r3, [r1, #0x18]
   16f10:      	mov	r6, r0
   16f14:      	cmp	r3, #0
   16f18:      	beq	0x16f94 <wlxs_input_group_notify_touch_frame+0x388> @ imm = #0x74
   16f1c:      	ldr	r7, [pc, #0x9c]         @ 0x16fc0 <wlxs_input_group_notify_touch_frame+0x3b4>
   16f20:      	mov	r3, #36
   16f24:      	mov	r1, #248
   16f28:      	mov	r0, #1
   16f2c:      	add	r7, pc, r7
   16f30:      	mov	r2, r7
   16f34:      	bl	0x1eb6c <wcalloc_real>  @ imm = #0x7c30
   16f38:      	ldr	r2, [r5]
   16f3c:      	ldr	r12, [r5, #0x4]
   16f40:      	mov	r1, r6
   16f44:      	str	r2, [r0, #0xf0]
   16f48:      	mov	r4, r0
   16f4c:      	str	r12, [r0, #0xf4]
   16f50:      	bl	0x1bc78 <wlxs_surface_post_frame+0x2a0> @ imm = #0x4d20
   16f54:      	mov	r0, r4
   16f58:      	ldr	r1, [r5, #0x18]
   16f5c:      	bl	0x1aca4 <wlxs_surface_set_alpha_picking_threshold+0x174> @ imm = #0x3d40
   16f60:      	mov	r0, r4
   16f64:      	bl	0x1c140 <wlxs_surface_add_view> @ imm = #0x51d4
   16f68:      	subs	r3, r0, #0
   16f6c:      	beq	0x16fb4 <wlxs_input_group_notify_touch_frame+0x3a8> @ imm = #0x40
   16f70:      	mov	lr, #255
   16f74:      	add	r0, r6, #40
   16f78:      	add	r1, r3, #12
   16f7c:      	str	lr, [r3, #0xf0]
   16f80:      	bl	0xc86c <wl_list_insert@plt> @ imm = #-0xa71c
   16f84:      	mov	r0, r4
   16f88:      	bl	0x1a794 <wlxs_surface_damage> @ imm = #0x3804
   16f8c:      	mov	r0, r4
   16f90:      	pop	{r3, r4, r5, r6, r7, pc}
   16f94:      	ldr	r0, [pc, #0x28]         @ 0x16fc4 <wlxs_input_group_notify_touch_frame+0x3b8>
   16f98:      	mov	r2, #35
   16f9c:      	ldr	r1, [pc, #0x24]         @ 0x16fc8 <wlxs_input_group_notify_touch_frame+0x3bc>
   16fa0:      	ldr	r4, [pc, #0x24]         @ 0x16fcc <wlxs_input_group_notify_touch_frame+0x3c0>
   16fa4:      	add	r0, pc, r0
   16fa8:      	add	r1, pc, r1
   16fac:      	add	r3, pc, r4
   16fb0:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xa8f0
   16fb4:      	mov	r0, r7
   16fb8:      	mov	r1, #42
   16fbc:      	bl	0x1e97c <oom_abort>     @ imm = #0x79b8
   16fc0:      	andeq	r10, r0, r12, asr #20
   16fc4:      	andeq	r10, r0, r4, asr #19
   16fc8:      	ldrdeq	r10, r11, [r0], -r0
   16fcc:      	andeq	r10, r0, r4, ror r9
   16fd0:      	ldr	r12, [r0, #0xf0]
   16fd4:      	ldr	r3, [r0, #0xf4]
   16fd8:      	add	r1, r12, r1
   16fdc:      	str	r1, [r0, #0xf0]
   16fe0:      	add	r2, r3, r2
   16fe4:      	str	r2, [r0, #0xf4]
   16fe8:      	bx	lr
   16fec:      	push	{r4, r5, r6, r7, lr}
   16ff0:      	sub	sp, sp, #12
   16ff4:      	mov	r6, r1
   16ff8:      	mov	r5, r2
   16ffc:      	mov	r4, r0
   17000:      	bl	0x1a70c <wlxs_surface_get_primary_view> @ imm = #0x3704
   17004:      	subs	r7, r0, #0
   17008:      	beq	0x1707c <wlxs_input_group_notify_touch_frame+0x470> @ imm = #0x6c
   1700c:      	ldr	r2, [r4, #0xf0]
   17010:      	ldr	r3, [r4, #0xf4]
   17014:      	sub	r6, r6, r2, lsl #8
   17018:      	sub	r5, r5, r3, lsl #8
   1701c:      	mov	r1, r6
   17020:      	mov	r2, r5
   17024:      	bl	0x1cebc <wlxs_view_move> @ imm = #0x5e90
   17028:      	cmp	r6, #0
   1702c:      	addgt	r6, r6, #128
   17030:      	suble	r6, r6, #127
   17034:      	add	r1, r6, #255
   17038:      	cmp	r6, #0
   1703c:      	ldr	r12, [r4, #0x24]
   17040:      	add	r0, r7, #260
   17044:      	movlt	r6, r1
   17048:      	cmp	r5, #0
   1704c:      	addgt	r5, r5, #128
   17050:      	suble	r5, r5, #127
   17054:      	cmp	r5, #0
   17058:      	add	r7, r5, #255
   1705c:      	ldr	r3, [r4, #0x20]
   17060:      	asr	r1, r6, #8
   17064:      	movge	r7, r5
   17068:      	str	r12, [sp]
   1706c:      	asr	r2, r7, #8
   17070:      	bl	0x17e5c <wlxs_region_union> @ imm = #0xde4
   17074:      	add	sp, sp, #12
   17078:      	pop	{r4, r5, r6, r7, pc}
   1707c:      	ldr	r0, [pc, #0x1c]         @ 0x170a0 <wlxs_input_group_notify_touch_frame+0x494>
   17080:      	mov	r2, #60
   17084:      	ldr	r4, [pc, #0x18]         @ 0x170a4 <wlxs_input_group_notify_touch_frame+0x498>
   17088:      	ldr	r6, [pc, #0x18]         @ 0x170a8 <wlxs_input_group_notify_touch_frame+0x49c>
   1708c:      	add	lr, pc, r0
   17090:      	add	r3, lr, #32
   17094:      	add	r0, pc, r4
   17098:      	add	r1, pc, r6
   1709c:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xa9dc
   170a0:      	muleq	r0, r4, r8
   170a4:      	andeq	r9, r0, r4, ror #9
   170a8:      	andeq	r10, r0, r0, ror #17
   170ac:      	push	{r4, lr}
   170b0:      	mov	r4, r1
   170b4:      	bl	0x1a70c <wlxs_surface_get_primary_view> @ imm = #0x3650
   170b8:      	cmp	r0, #0
   170bc:      	beq	0x170cc <wlxs_input_group_notify_touch_frame+0x4c0> @ imm = #0x8
   170c0:      	mov	r1, r4
   170c4:      	pop	{r4, lr}
   170c8:      	b	0x1cfd0 <wlxs_view_set_alpha> @ imm = #0x5f00
   170cc:      	ldr	r3, [pc, #0x1c]         @ 0x170f0 <wlxs_input_group_notify_touch_frame+0x4e4>
   170d0:      	mov	r2, #72
   170d4:      	ldr	r0, [pc, #0x18]         @ 0x170f4 <wlxs_input_group_notify_touch_frame+0x4e8>
   170d8:      	ldr	r12, [pc, #0x18]        @ 0x170f8 <wlxs_input_group_notify_touch_frame+0x4ec>
   170dc:      	add	r1, pc, r3
   170e0:      	add	r3, r1, #52
   170e4:      	add	r0, pc, r0
   170e8:      	add	r1, pc, r12
   170ec:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xaa2c
   170f0:      	andeq	r10, r0, r4, asr #16
   170f4:      	muleq	r0, r4, r4
   170f8:      	muleq	r0, r0, r8
   170fc:      	push	{r4, lr}
   17100:      	mov	r4, r0
   17104:      	bl	0x1a794 <wlxs_surface_damage> @ imm = #0x3688
   17108:      	mov	r0, r4
   1710c:      	bl	0x1bd74 <wlxs_surface_post_frame+0x39c> @ imm = #0x4c60
   17110:      	mov	r0, r4
   17114:      	pop	{r4, lr}
   17118:      	b	0xc728 <free@plt>       @ imm = #-0xa9f8
   1711c:      	push	{r4, lr}
   17120:      	subs	r4, r0, #0
   17124:      	beq	0x17164 <wlxs_input_group_notify_touch_frame+0x558> @ imm = #0x38
   17128:      	ldr	r3, [r4]
   1712c:      	lsl	r1, r1, #4
   17130:      	cmp	r1, r3
   17134:      	strls	r1, [r4]
   17138:      	bhi	0x17144 <wlxs_input_group_notify_touch_frame+0x538> @ imm = #0x4
   1713c:      	ldr	r0, [r4, #0x8]
   17140:      	pop	{r4, pc}
   17144:      	rsb	r1, r3, r1
   17148:      	bl	0xc77c <wl_array_add@plt> @ imm = #-0xa9d4
   1714c:      	cmp	r0, #0
   17150:      	bne	0x1713c <wlxs_input_group_notify_touch_frame+0x530> @ imm = #-0x1c
   17154:      	ldr	r0, [pc, #0x28]         @ 0x17184 <wlxs_input_group_notify_touch_frame+0x578>
   17158:      	movw	r1, #0x159
   1715c:      	add	r0, pc, r0
   17160:      	bl	0x1e97c <oom_abort>     @ imm = #0x7814
   17164:      	ldr	r2, [pc, #0x1c]         @ 0x17188 <wlxs_input_group_notify_touch_frame+0x57c>
   17168:      	ldr	r4, [pc, #0x1c]         @ 0x1718c <wlxs_input_group_notify_touch_frame+0x580>
   1716c:      	ldr	r12, [pc, #0x1c]        @ 0x17190 <wlxs_input_group_notify_touch_frame+0x584>
   17170:      	add	r0, pc, r2
   17174:      	add	r1, pc, r4
   17178:      	mov	r2, #340
   1717c:      	add	r3, pc, r12
   17180:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xaac0
   17184:      	andeq	r10, r0, r8, lsr r10
   17188:      	andeq	r7, r0, r0, lsl pc
   1718c:      	andeq	r10, r0, r0, lsr #20
   17190:      	andeq	r10, r0, r8, lsl #16

00017194 <wlxs_rect_overlaps>:
   17194:      	ldr	r12, [r0]
   17198:      	add	r3, r1, r3
   1719c:      	str	r4, [sp, #-0x4]!
   171a0:      	cmp	r3, r12
   171a4:      	ble	0x171bc <wlxs_rect_overlaps+0x28> @ imm = #0x10
   171a8:      	ldr	r4, [sp, #0x4]
   171ac:      	ldr	r3, [r0, #0x4]
   171b0:      	add	r12, r2, r4
   171b4:      	cmp	r12, r3
   171b8:      	bgt	0x171c8 <wlxs_rect_overlaps+0x34> @ imm = #0x8
   171bc:      	mov	r0, #0
   171c0:      	ldr	r4, [sp], #4
   171c4:      	bx	lr
   171c8:      	ldr	r3, [r0, #0x8]
   171cc:      	cmp	r1, r3
   171d0:      	bge	0x171bc <wlxs_rect_overlaps+0x28> @ imm = #-0x1c
   171d4:      	ldr	r0, [r0, #0xc]
   171d8:      	ldr	r4, [sp], #4
   171dc:      	cmp	r2, r0
   171e0:      	movge	r0, #0
   171e4:      	movlt	r0, #1
   171e8:      	bx	lr

000171ec <wlxs_rect_is_empty>:
   171ec:      	ldr	r2, [r0]
   171f0:      	ldr	r3, [r0, #0x8]
   171f4:      	cmp	r2, r3
   171f8:      	bge	0x17214 <wlxs_rect_is_empty+0x28> @ imm = #0x14
   171fc:      	ldr	r1, [r0, #0x4]
   17200:      	ldr	r12, [r0, #0xc]
   17204:      	cmp	r1, r12
   17208:      	movlt	r0, #0
   1720c:      	movge	r0, #1
   17210:      	bx	lr
   17214:      	mov	r0, #1
   17218:      	bx	lr

0001721c <wlxs_rect_intersect>:
   1721c:      	cmp	r0, #0
   17220:      	push	{r3, r4, r5, lr}
   17224:      	beq	0x17294 <wlxs_rect_intersect+0x78> @ imm = #0x68
   17228:      	ldr	r12, [r0]
   1722c:      	add	r3, r1, r3
   17230:      	ldr	r5, [sp, #0x10]
   17234:      	cmp	r1, r12
   17238:      	strgt	r1, [r0]
   1723c:      	add	r4, r2, r5
   17240:      	movgt	r12, r1
   17244:      	ldr	r1, [r0, #0x4]
   17248:      	cmp	r2, r1
   1724c:      	strgt	r2, [r0, #0x4]
   17250:      	ldr	r2, [r0, #0x8]
   17254:      	cmp	r3, r2
   17258:      	strlt	r3, [r0, #0x8]
   1725c:      	movlt	r2, r3
   17260:      	ldr	r3, [r0, #0xc]
   17264:      	cmp	r4, r3
   17268:      	strlt	r4, [r0, #0xc]
   1726c:      	cmp	r12, r2
   17270:      	bge	0x1728c <wlxs_rect_intersect+0x70> @ imm = #0x14
   17274:      	ldr	r12, [r0, #0x4]
   17278:      	ldr	r1, [r0, #0xc]
   1727c:      	cmp	r12, r1
   17280:      	movge	r0, #0
   17284:      	movlt	r0, #1
   17288:      	pop	{r3, r4, r5, pc}
   1728c:      	mov	r0, #0
   17290:      	pop	{r3, r4, r5, pc}
   17294:      	ldr	r0, [pc, #0x1c]         @ 0x172b8 <wlxs_rect_intersect+0x9c>
   17298:      	mov	r2, #229
   1729c:      	ldr	r5, [pc, #0x18]         @ 0x172bc <wlxs_rect_intersect+0xa0>
   172a0:      	ldr	lr, [pc, #0x18]         @ 0x172c0 <wlxs_rect_intersect+0xa4>
   172a4:      	add	r4, pc, r0
   172a8:      	add	r3, r4, #20
   172ac:      	add	r0, pc, r5
   172b0:      	add	r1, pc, lr
   172b4:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xabf4
   172b8:      	andeq	r10, r0, r0, ror #13
   172bc:      	strdeq	r10, r11, [r0], -r4
   172c0:      	andeq	r10, r0, r4, ror #17

000172c4 <wlxs_rects_bounding>:
   172c4:      	cmp	r0, #0
   172c8:      	push	{r3, lr}
   172cc:      	beq	0x1731c <wlxs_rects_bounding+0x58> @ imm = #0x48
   172d0:      	cmp	r1, #0
   172d4:      	beq	0x17340 <wlxs_rects_bounding+0x7c> @ imm = #0x64
   172d8:      	ldr	r3, [r1]
   172dc:      	ldr	r2, [r0]
   172e0:      	ldr	r12, [r1, #0x4]
   172e4:      	cmp	r2, r3
   172e8:      	strgt	r3, [r0]
   172ec:      	ldr	r3, [r0, #0x4]
   172f0:      	ldr	r2, [r0, #0x8]
   172f4:      	cmp	r3, r12
   172f8:      	strgt	r12, [r0, #0x4]
   172fc:      	ldr	r12, [r1, #0x8]
   17300:      	ldr	r1, [r1, #0xc]
   17304:      	ldr	r3, [r0, #0xc]
   17308:      	cmp	r2, r12
   1730c:      	strlt	r12, [r0, #0x8]
   17310:      	cmp	r3, r1
   17314:      	strlt	r1, [r0, #0xc]
   17318:      	pop	{r3, pc}
   1731c:      	ldr	r2, [pc, #0x40]         @ 0x17364 <wlxs_rects_bounding+0xa0>
   17320:      	ldr	r0, [pc, #0x40]         @ 0x17368 <wlxs_rects_bounding+0xa4>
   17324:      	ldr	lr, [pc, #0x40]         @ 0x1736c <wlxs_rects_bounding+0xa8>
   17328:      	add	r3, pc, r2
   1732c:      	add	r0, pc, r0
   17330:      	mov	r2, #237
   17334:      	add	r3, r3, #40
   17338:      	add	r1, pc, lr
   1733c:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xac7c
   17340:      	ldr	r0, [pc, #0x28]         @ 0x17370 <wlxs_rects_bounding+0xac>
   17344:      	mov	r2, #238
   17348:      	ldr	r12, [pc, #0x24]        @ 0x17374 <wlxs_rects_bounding+0xb0>
   1734c:      	ldr	r1, [pc, #0x24]         @ 0x17378 <wlxs_rects_bounding+0xb4>
   17350:      	add	lr, pc, r0
   17354:      	add	r3, lr, #40
   17358:      	add	r0, pc, r12
   1735c:      	add	r1, pc, r1
   17360:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xaca0
   17364:      	andeq	r10, r0, r12, asr r6
   17368:      	andeq	r10, r0, r4, ror r8
   1736c:      	andeq	r10, r0, r12, asr r8
   17370:      	andeq	r10, r0, r4, lsr r6
   17374:      	andeq	r10, r0, r0, asr r8
   17378:      	andeq	r10, r0, r8, lsr r8

0001737c <wlxs_region_init>:
   1737c:      	cmp	r0, #0
   17380:      	push	{r3, lr}
   17384:      	beq	0x17390 <wlxs_region_init+0x14> @ imm = #0x4
   17388:      	pop	{r3, lr}
   1738c:      	b	0xc968 <wl_array_init@plt> @ imm = #-0xaa2c
   17390:      	ldr	r3, [pc, #0x1c]         @ 0x173b4 <wlxs_region_init+0x38>
   17394:      	mov	r2, #248
   17398:      	ldr	r0, [pc, #0x18]         @ 0x173b8 <wlxs_region_init+0x3c>
   1739c:      	ldr	r12, [pc, #0x18]        @ 0x173bc <wlxs_region_init+0x40>
   173a0:      	add	r1, pc, r3
   173a4:      	add	r3, r1, #60
   173a8:      	add	r0, pc, r0
   173ac:      	add	r1, pc, r12
   173b0:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xacf0
   173b4:      	andeq	r10, r0, r4, ror #11
   173b8:      	ldrdeq	r7, r8, [r0], -r8
   173bc:      	andeq	r10, r0, r8, ror #15

000173c0 <wlxs_region_fini>:
   173c0:      	push	{r4, lr}
   173c4:      	subs	r4, r0, #0
   173c8:      	beq	0x173dc <wlxs_region_fini+0x1c> @ imm = #0xc
   173cc:      	bl	0xc65c <wl_array_release@plt> @ imm = #-0xad78
   173d0:      	mov	r0, r4
   173d4:      	pop	{r4, lr}
   173d8:      	b	0xc968 <wl_array_init@plt> @ imm = #-0xaa78
   173dc:      	ldr	r3, [pc, #0x1c]         @ 0x17400 <wlxs_region_fini+0x40>
   173e0:      	mov	r2, #256
   173e4:      	ldr	r0, [pc, #0x18]         @ 0x17404 <wlxs_region_fini+0x44>
   173e8:      	ldr	r12, [pc, #0x18]        @ 0x17408 <wlxs_region_fini+0x48>
   173ec:      	add	r1, pc, r3
   173f0:      	add	r3, r1, #80
   173f4:      	add	r0, pc, r0
   173f8:      	add	r1, pc, r12
   173fc:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xad3c
   17400:      	muleq	r0, r8, r5
   17404:      	andeq	r7, r0, r12, lsl #25
   17408:      	muleq	r0, r12, r7

0001740c <wlxs_region_copy>:
   1740c:      	cmp	r1, #0
   17410:      	push	{r3, lr}
   17414:      	beq	0x17460 <wlxs_region_copy+0x54> @ imm = #0x44
   17418:      	cmp	r0, #0
   1741c:      	beq	0x1743c <wlxs_region_copy+0x30> @ imm = #0x18
   17420:      	bl	0xc5a8 <wl_array_copy@plt> @ imm = #-0xae80
   17424:      	cmp	r0, #0
   17428:      	popeq	{r3, pc}
   1742c:      	ldr	r0, [pc, #0x50]         @ 0x17484 <wlxs_region_copy+0x78>
   17430:      	movw	r1, #0x10e
   17434:      	add	r0, pc, r0
   17438:      	bl	0x1e97c <oom_abort>     @ imm = #0x753c
   1743c:      	ldr	r1, [pc, #0x44]         @ 0x17488 <wlxs_region_copy+0x7c>
   17440:      	movw	r2, #0x10a
   17444:      	ldr	lr, [pc, #0x40]         @ 0x1748c <wlxs_region_copy+0x80>
   17448:      	add	r12, pc, r1
   1744c:      	ldr	r1, [pc, #0x3c]         @ 0x17490 <wlxs_region_copy+0x84>
   17450:      	add	r0, pc, lr
   17454:      	add	r3, r12, #100
   17458:      	add	r1, pc, r1
   1745c:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xad9c
   17460:      	ldr	r2, [pc, #0x2c]         @ 0x17494 <wlxs_region_copy+0x88>
   17464:      	ldr	r0, [pc, #0x2c]         @ 0x17498 <wlxs_region_copy+0x8c>
   17468:      	ldr	r12, [pc, #0x2c]        @ 0x1749c <wlxs_region_copy+0x90>
   1746c:      	add	r3, pc, r2
   17470:      	add	r0, pc, r0
   17474:      	movw	r2, #0x109
   17478:      	add	r3, r3, #100
   1747c:      	add	r1, pc, r12
   17480:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xadc0
   17484:      	andeq	r10, r0, r0, ror #14
   17488:      	andeq	r10, r0, r12, lsr r5
   1748c:      	andeq	r10, r0, r4, ror #14
   17490:      	andeq	r10, r0, r12, lsr r7
   17494:      	andeq	r10, r0, r8, lsl r5
   17498:      	andeq	r10, r0, r0, asr #14
   1749c:      	andeq	r10, r0, r8, lsl r7

000174a0 <wlxs_region_swap>:
   174a0:      	str	r4, [sp, #-0x4]!
   174a4:      	mov	r3, r0
   174a8:      	mov	r4, r1
   174ac:      	sub	sp, sp, #20
   174b0:      	ldm	r1, {r0, r1, r2}
   174b4:      	add	r12, sp, #4
   174b8:      	stm	r12, {r0, r1, r2}
   174bc:      	ldm	r3, {r0, r1, r2}
   174c0:      	stm	r4, {r0, r1, r2}
   174c4:      	ldm	r12, {r0, r1, r2}
   174c8:      	stm	r3, {r0, r1, r2}
   174cc:      	add	sp, sp, #20
   174d0:      	ldr	r4, [sp], #4
   174d4:      	bx	lr

000174d8 <wlxs_region_clear>:
   174d8:      	mov	r3, #0
   174dc:      	str	r3, [r0]
   174e0:      	bx	lr

000174e4 <wlxs_region_reset>:
   174e4:      	push	{r4, lr}
   174e8:      	mov	r4, r0
   174ec:      	bl	0xc65c <wl_array_release@plt> @ imm = #-0xae98
   174f0:      	mov	r0, r4
   174f4:      	pop	{r4, lr}
   174f8:      	b	0xc968 <wl_array_init@plt> @ imm = #-0xab98
   174fc:      	push	{r4, lr}
   17500:      	subs	r4, r0, #0
   17504:      	beq	0x1754c <wlxs_region_reset+0x68> @ imm = #0x40
   17508:      	ldr	r3, [r4]
   1750c:      	ldr	r12, [r4, #0x8]
   17510:      	lsr	r2, r3, #4
   17514:      	sub	r0, r2, #1
   17518:      	cmp	r0, r1
   1751c:      	ble	0x17540 <wlxs_region_reset+0x5c> @ imm = #0x1c
   17520:      	rsb	r3, r1, r0
   17524:      	lsl	lr, r1, #4
   17528:      	add	r1, lr, #16
   1752c:      	add	r0, r12, lr
   17530:      	lsl	r2, r3, #4
   17534:      	add	r1, r12, r1
   17538:      	bl	0xc974 <memmove@plt>    @ imm = #-0xabcc
   1753c:      	ldr	r3, [r4]
   17540:      	sub	r12, r3, #16
   17544:      	str	r12, [r4]
   17548:      	pop	{r4, pc}
   1754c:      	ldr	r4, [pc, #0x1c]         @ 0x17570 <wlxs_region_reset+0x8c>
   17550:      	movw	r2, #0x129
   17554:      	ldr	r0, [pc, #0x18]         @ 0x17574 <wlxs_region_reset+0x90>
   17558:      	ldr	r1, [pc, #0x18]         @ 0x17578 <wlxs_region_reset+0x94>
   1755c:      	add	lr, pc, r4
   17560:      	add	r0, pc, r0
   17564:      	add	r3, lr, #120
   17568:      	add	r1, pc, r1
   1756c:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xaeac
   17570:      	andeq	r10, r0, r8, lsr #8
   17574:      	andeq	r7, r0, r0, lsr #22
   17578:      	andeq	r10, r0, r12, lsr #12
   1757c:      	push	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
   17580:      	subs	r4, r0, #0
   17584:      	sub	sp, sp, #76
   17588:      	mov	r8, r1
   1758c:      	mov	r5, r2
   17590:      	mov	r7, r3
   17594:      	str	r4, [sp, #0xc]
   17598:      	ldr	r6, [sp, #0x70]
   1759c:      	beq	0x17874 <wlxs_region_reset+0x390> @ imm = #0x2d0
   175a0:      	ldr	r12, [sp, #0xc]
   175a4:      	ldr	r3, [r12]
   175a8:      	lsr	r10, r3, #4
   175ac:      	add	r11, r10, #1
   175b0:      	mov	r1, r11
   175b4:      	mov	r9, r11
   175b8:      	bl	0x1711c <wlxs_input_group_notify_touch_frame+0x510> @ imm = #-0x4a4
   175bc:      	add	r1, r0, r10, lsl #4
   175c0:      	str	r8, [r0, r10, lsl #4]
   175c4:      	stmib	r1, {r5, r7}
   175c8:      	str	r6, [r1, #0xc]
   175cc:      	cmp	r10, #0
   175d0:      	ble	0x17824 <wlxs_region_reset+0x340> @ imm = #0x24c
   175d4:      	mov	r11, #0
   175d8:      	b	0x1768c <wlxs_region_reset+0x1a8> @ imm = #0xac
   175dc:      	ldr	r6, [sp, #0x24]
   175e0:      	add	r12, sp, #72
   175e4:      	add	lr, r12, r6, lsl #2
   175e8:      	ldr	r12, [lr, #-0x20]
   175ec:      	ldr	r6, [lr, #-0x18]
   175f0:      	ldr	lr, [lr, #-0x10]
   175f4:      	str	r12, [r0, r9, lsl #4]
   175f8:      	str	r6, [sp, #0x14]
   175fc:      	ldr	r6, [r0, r1]
   17600:      	str	r7, [r5, #0xc]
   17604:      	ldr	r7, [sp, #0x14]
   17608:      	cmp	r12, r6
   1760c:      	stmib	r5, {r7, lr}
   17610:      	beq	0x17858 <wlxs_region_reset+0x374> @ imm = #0x240
   17614:      	mov	r12, #2
   17618:      	mov	r7, #1
   1761c:      	ldr	r2, [r2, #0xc]
   17620:      	cmp	r8, r2
   17624:      	beq	0x17664 <wlxs_region_reset+0x180> @ imm = #0x38
   17628:      	ldr	lr, [sp, #0x18]
   1762c:      	add	r8, sp, #72
   17630:      	add	r2, r5, r7, lsl #4
   17634:      	add	lr, r8, lr, lsl #2
   17638:      	ldr	r6, [lr, #-0x20]
   1763c:      	ldr	r8, [lr, #-0x10]
   17640:      	ldr	lr, [lr, #-0x8]
   17644:      	str	r6, [r5, r7, lsl #4]
   17648:      	ldr	r0, [r0, r1]
   1764c:      	str	r4, [r2, #0x4]
   17650:      	cmp	r6, r0
   17654:      	str	r8, [r2, #0x8]
   17658:      	str	lr, [r2, #0xc]
   1765c:      	beq	0x17844 <wlxs_region_reset+0x360> @ imm = #0x1e0
   17660:      	add	r12, r12, #1
   17664:      	sub	r4, r12, #2
   17668:      	mov	r1, r11
   1766c:      	ldr	r0, [sp, #0xc]
   17670:      	bl	0x174fc <wlxs_region_reset+0x18> @ imm = #-0x17c
   17674:      	add	r9, r9, r4
   17678:      	sub	r10, r10, #1
   1767c:      	sub	r11, r11, #1
   17680:      	add	r11, r11, #1
   17684:      	cmp	r10, r11
   17688:      	ble	0x17824 <wlxs_region_reset+0x340> @ imm = #0x194
   1768c:      	add	r1, r9, #2
   17690:      	ldr	r0, [sp, #0xc]
   17694:      	bl	0x1711c <wlxs_input_group_notify_touch_frame+0x510> @ imm = #-0x580
   17698:      	lsl	r1, r10, #4
   1769c:      	add	r3, r0, r1
   176a0:      	ldr	r4, [r0, r11, lsl #4]
   176a4:      	add	r2, r0, r11, lsl #4
   176a8:      	ldr	r5, [r0, r10, lsl #4]
   176ac:      	ldmib	r3, {r6, r12}
   176b0:      	ldr	r8, [r3, #0xc]
   176b4:      	cmp	r12, r4
   176b8:      	blt	0x17680 <wlxs_region_reset+0x19c> @ imm = #-0x40
   176bc:      	ldr	r7, [r2, #0x4]
   176c0:      	cmp	r8, r7
   176c4:      	str	r7, [sp, #0x8]
   176c8:      	ble	0x17680 <wlxs_region_reset+0x19c> @ imm = #-0x50
   176cc:      	ldr	lr, [r2, #0x8]
   176d0:      	cmp	r5, lr
   176d4:      	str	lr, [sp, #0x10]
   176d8:      	bgt	0x17680 <wlxs_region_reset+0x19c> @ imm = #-0x60
   176dc:      	ldr	r7, [r2, #0xc]
   176e0:      	cmp	r6, r7
   176e4:      	str	r7, [sp, #0x14]
   176e8:      	bge	0x17680 <wlxs_region_reset+0x19c> @ imm = #-0x70
   176ec:      	ldr	r7, [sp, #0x8]
   176f0:      	cmp	r5, r4
   176f4:      	movge	lr, #0
   176f8:      	movlt	lr, #1
   176fc:      	cmp	r6, r7
   17700:      	str	lr, [sp, #0x1c]
   17704:      	movge	r7, #0
   17708:      	movlt	r7, #1
   1770c:      	add	lr, lr, r7
   17710:      	str	r7, [sp, #0x24]
   17714:      	ldr	r7, [sp, #0x10]
   17718:      	cmp	r12, r7
   1771c:      	movle	r7, #0
   17720:      	movgt	r7, #1
   17724:      	add	lr, r7, lr
   17728:      	str	r7, [sp, #0x20]
   1772c:      	ldr	r7, [sp, #0x14]
   17730:      	cmp	r8, r7
   17734:      	movle	r7, #0
   17738:      	movgt	r7, #1
   1773c:      	adds	lr, r7, lr
   17740:      	str	r7, [sp, #0x18]
   17744:      	str	lr, [sp, #0x4]
   17748:      	beq	0x17810 <wlxs_region_reset+0x32c> @ imm = #0xc0
   1774c:      	cmp	lr, #4
   17750:      	mvneq	r4, #0
   17754:      	beq	0x17668 <wlxs_region_reset+0x184> @ imm = #-0xf4
   17758:      	ldr	lr, [sp, #0x1c]
   1775c:      	add	r7, sp, #72
   17760:      	str	r4, [sp, #0x28]
   17764:      	add	r4, sp, #72
   17768:      	str	r5, [sp, #0x2c]
   1776c:      	add	r7, r7, lr, lsl #2
   17770:      	ldr	lr, [sp, #0x20]
   17774:      	str	r7, [sp, #0x4]
   17778:      	ldr	r5, [sp, #0x8]
   1777c:      	add	r7, r4, lr, lsl #2
   17780:      	ldr	r4, [sp, #0x24]
   17784:      	str	r7, [sp, #0x20]
   17788:      	add	r7, sp, #72
   1778c:      	eor	lr, r4, #1
   17790:      	str	r5, [sp, #0x30]
   17794:      	str	r6, [sp, #0x34]
   17798:      	add	r4, r7, lr, lsl #2
   1779c:      	ldr	r7, [sp, #0x4]
   177a0:      	str	r4, [sp, #0x1c]
   177a4:      	ldr	lr, [sp, #0x18]
   177a8:      	ldr	r5, [r7, #-0x20]
   177ac:      	ldr	r7, [sp, #0x1c]
   177b0:      	eor	r4, lr, #1
   177b4:      	add	lr, sp, #72
   177b8:      	str	r12, [sp, #0x3c]
   177bc:      	add	r4, lr, r4, lsl #2
   177c0:      	ldr	lr, [sp, #0x10]
   177c4:      	ldr	r7, [r7, #-0x18]
   177c8:      	str	r5, [r0, r1]
   177cc:      	add	r5, r0, r9, lsl #4
   177d0:      	str	lr, [sp, #0x38]
   177d4:      	str	r7, [r3, #0x4]
   177d8:      	ldr	lr, [r2, #0x4]
   177dc:      	ldr	r12, [sp, #0x14]
   177e0:      	cmp	r6, lr
   177e4:      	ldr	r6, [sp, #0x20]
   177e8:      	str	r8, [sp, #0x44]
   177ec:      	str	r12, [sp, #0x40]
   177f0:      	ldr	lr, [r6, #-0x10]
   177f4:      	ldr	r4, [r4, #-0x8]
   177f8:      	str	lr, [r3, #0x8]
   177fc:      	str	r4, [r3, #0xc]
   17800:      	bne	0x175dc <wlxs_region_reset+0xf8> @ imm = #-0x22c
   17804:      	mov	r12, #1
   17808:      	mov	r7, #0
   1780c:      	b	0x1761c <wlxs_region_reset+0x138> @ imm = #-0x1f8
   17810:      	mov	r1, r10
   17814:      	ldr	r0, [sp, #0xc]
   17818:      	bl	0x174fc <wlxs_region_reset+0x18> @ imm = #-0x324
   1781c:      	sub	r9, r9, #1
   17820:      	sub	r10, r10, #1
   17824:      	add	r10, r10, #1
   17828:      	cmp	r9, r10
   1782c:      	bgt	0x175cc <wlxs_region_reset+0xe8> @ imm = #-0x268
   17830:      	ldr	r0, [sp, #0xc]
   17834:      	mov	r1, r9
   17838:      	add	sp, sp, #76
   1783c:      	pop	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
   17840:      	b	0x1711c <wlxs_input_group_notify_touch_frame+0x510> @ imm = #-0x72c
   17844:      	ldr	r1, [r3, #0x8]
   17848:      	cmp	r8, r1
   1784c:      	streq	lr, [r3, #0xc]
   17850:      	bne	0x17660 <wlxs_region_reset+0x17c> @ imm = #-0x1f8
   17854:      	b	0x17664 <wlxs_region_reset+0x180> @ imm = #-0x1f8
   17858:      	ldr	r12, [r3, #0x8]
   1785c:      	cmp	lr, r12
   17860:      	streq	r7, [r3, #0x4]
   17864:      	moveq	r12, #1
   17868:      	moveq	r7, #0
   1786c:      	bne	0x17614 <wlxs_region_reset+0x130> @ imm = #-0x260
   17870:      	b	0x1761c <wlxs_region_reset+0x138> @ imm = #-0x25c
   17874:      	ldr	r3, [pc, #0x1c]         @ 0x17898 <wlxs_region_reset+0x3b4>
   17878:      	mov	r2, #516
   1787c:      	ldr	r7, [pc, #0x18]         @ 0x1789c <wlxs_region_reset+0x3b8>
   17880:      	ldr	r6, [pc, #0x18]         @ 0x178a0 <wlxs_region_reset+0x3bc>
   17884:      	add	r5, pc, r3
   17888:      	add	r0, pc, r7
   1788c:      	add	r3, r5, #144
   17890:      	add	r1, pc, r6
   17894:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xb1d4
   17898:      	andeq	r10, r0, r0, lsl #2
   1789c:      	strdeq	r7, r8, [r0], -r8
   178a0:      	andeq	r10, r0, r4, lsl #6

000178a4 <wlxs_region_intersect>:
   178a4:      	push	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
   178a8:      	cmp	r0, #0
   178ac:      	sub	sp, sp, #12
   178b0:      	mov	r9, r1
   178b4:      	str	r0, [sp, #0x4]
   178b8:      	ldr	r1, [sp, #0x30]
   178bc:      	beq	0x17960 <wlxs_region_intersect+0xbc> @ imm = #0x9c
   178c0:      	ldr	r0, [sp, #0x4]
   178c4:      	add	r11, r9, r3
   178c8:      	add	r10, r2, r1
   178cc:      	ldr	r8, [r0]
   178d0:      	ldr	r7, [r0, #0x8]
   178d4:      	lsrs	r8, r8, #4
   178d8:      	beq	0x17958 <wlxs_region_intersect+0xb4> @ imm = #0x78
   178dc:      	mov	r4, #0
   178e0:      	ldr	r6, [r7, r4, lsl #4]
   178e4:      	add	r12, r7, r4, lsl #4
   178e8:      	cmp	r9, r6
   178ec:      	ldr	r5, [r12, #0x8]
   178f0:      	ldr	r3, [r12, #0x4]
   178f4:      	strgt	r9, [r7, r4, lsl #4]
   178f8:      	movgt	r6, r9
   178fc:      	ldr	r1, [r12, #0xc]
   17900:      	cmp	r2, r3
   17904:      	strgt	r2, [r12, #0x4]
   17908:      	cmp	r11, r5
   1790c:      	strlt	r11, [r12, #0x8]
   17910:      	movlt	r5, r11
   17914:      	cmp	r10, r1
   17918:      	strlt	r10, [r12, #0xc]
   1791c:      	cmp	r6, r5
   17920:      	bge	0x17938 <wlxs_region_intersect+0x94> @ imm = #0x10
   17924:      	ldr	r0, [r12, #0x4]
   17928:      	ldr	r6, [r12, #0xc]
   1792c:      	cmp	r0, r6
   17930:      	addlt	r4, r4, #1
   17934:      	blt	0x17950 <wlxs_region_intersect+0xac> @ imm = #0x14
   17938:      	ldr	r0, [sp, #0x4]
   1793c:      	mov	r1, r4
   17940:      	str	r2, [sp]
   17944:      	bl	0x174fc <wlxs_region_reset+0x18> @ imm = #-0x450
   17948:      	ldr	r2, [sp]
   1794c:      	sub	r8, r8, #1
   17950:      	cmp	r8, r4
   17954:      	bgt	0x178e0 <wlxs_region_intersect+0x3c> @ imm = #-0x7c
   17958:      	add	sp, sp, #12
   1795c:      	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}
   17960:      	ldr	r2, [pc, #0x1c]         @ 0x17984 <wlxs_region_intersect+0xe0>
   17964:      	ldr	r9, [pc, #0x1c]         @ 0x17988 <wlxs_region_intersect+0xe4>
   17968:      	ldr	r11, [pc, #0x1c]        @ 0x1798c <wlxs_region_intersect+0xe8>
   1796c:      	add	lr, pc, r2
   17970:      	add	r0, pc, r9
   17974:      	mov	r2, #332
   17978:      	add	r3, lr, #160
   1797c:      	add	r1, pc, r11
   17980:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xb2c0
   17984:      	andeq	r10, r0, r8, lsl r0
   17988:      	andeq	r7, r0, r0, lsl r7
   1798c:      	andeq	r10, r0, r8, lsl r2

00017990 <wlxs_region_capacity>:
   17990:      	ldr	r0, [r0, #0x4]
   17994:      	lsr	r0, r0, #4
   17998:      	bx	lr

0001799c <wlxs_region_reserve>:
   1799c:      	push	{r4, lr}
   179a0:      	mov	r4, r0
   179a4:      	bl	0x1711c <wlxs_input_group_notify_touch_frame+0x510> @ imm = #-0x890
   179a8:      	mov	r3, #0
   179ac:      	str	r3, [r4]
   179b0:      	pop	{r4, pc}

000179b4 <wlxs_region_merge_rects>:
   179b4:      	push	{r4, r5, r6, r7, r8, r9, r10, r11}
   179b8:      	sub	sp, sp, #16
   179bc:      	ldr	r7, [r0]
   179c0:      	str	r0, [sp, #0xc]
   179c4:      	ldr	r6, [r0, #0x8]
   179c8:      	lsrs	r7, r7, #4
   179cc:      	beq	0x17abc <wlxs_region_merge_rects+0x108> @ imm = #0xe8
   179d0:      	mov	r8, #0
   179d4:      	add	r11, r8, #1
   179d8:      	cmp	r11, r7
   179dc:      	add	r5, r6, #12
   179e0:      	mov	r9, r6
   179e4:      	bge	0x17abc <wlxs_region_merge_rects+0x108> @ imm = #0xd0
   179e8:      	mov	r12, r11
   179ec:      	b	0x17a08 <wlxs_region_merge_rects+0x54> @ imm = #0x14
   179f0:      	ldr	r0, [r4, #0x4]
   179f4:      	cmp	r0, r1
   179f8:      	beq	0x17ad0 <wlxs_region_merge_rects+0x11c> @ imm = #0xd0
   179fc:      	add	r12, r12, #1
   17a00:      	cmp	r12, r7
   17a04:      	bge	0x17a9c <wlxs_region_merge_rects+0xe8> @ imm = #0x90
   17a08:      	cmp	r12, r8
   17a0c:      	beq	0x179fc <wlxs_region_merge_rects+0x48> @ imm = #-0x18
   17a10:      	ldr	r3, [r5, #-0xc]
   17a14:      	add	r4, r6, r12, lsl #4
   17a18:      	ldr	r2, [r6, r12, lsl #4]
   17a1c:      	cmp	r3, r2
   17a20:      	ldrne	r1, [r5, #-0x8]
   17a24:      	bne	0x179f0 <wlxs_region_merge_rects+0x3c> @ imm = #-0x3c
   17a28:      	ldr	r1, [r4, #0x8]
   17a2c:      	ldr	r0, [r9, #0x8]
   17a30:      	cmp	r0, r1
   17a34:      	ldr	r1, [r5, #-0x8]
   17a38:      	bne	0x179f0 <wlxs_region_merge_rects+0x3c> @ imm = #-0x50
   17a3c:      	ldr	r10, [r4, #0xc]
   17a40:      	cmp	r1, r10
   17a44:      	str	r10, [sp, #0x4]
   17a48:      	beq	0x17b0c <wlxs_region_merge_rects+0x158> @ imm = #0xbc
   17a4c:      	ldr	r10, [r9, #0xc]
   17a50:      	ldr	r0, [r4, #0x4]
   17a54:      	cmp	r10, r0
   17a58:      	str	r10, [sp, #0x8]
   17a5c:      	bne	0x179f4 <wlxs_region_merge_rects+0x40> @ imm = #-0x70
   17a60:      	cmp	r1, r0
   17a64:      	strgt	r0, [r5, #-0x8]
   17a68:      	ldmib	sp, {r0, r2}
   17a6c:      	cmp	r0, r2
   17a70:      	strgt	r0, [r9, #0xc]
   17a74:      	sub	r7, r7, #1
   17a78:      	cmp	r7, r12
   17a7c:      	movle	r12, #0
   17a80:      	ble	0x17a00 <wlxs_region_merge_rects+0x4c> @ imm = #-0x88
   17a84:      	add	r2, r6, r7, lsl #4
   17a88:      	mov	r12, #0
   17a8c:      	cmp	r12, r7
   17a90:      	ldm	r2, {r0, r1, r2, r3}
   17a94:      	stm	r4, {r0, r1, r2, r3}
   17a98:      	blt	0x17a08 <wlxs_region_merge_rects+0x54> @ imm = #-0x98
   17a9c:      	cmp	r11, r7
   17aa0:      	add	r9, r9, #16
   17aa4:      	add	r5, r5, #16
   17aa8:      	bge	0x17abc <wlxs_region_merge_rects+0x108> @ imm = #0xc
   17aac:      	mov	r8, r11
   17ab0:      	add	r11, r8, #1
   17ab4:      	cmp	r11, r7
   17ab8:      	blt	0x179e8 <wlxs_region_merge_rects+0x34> @ imm = #-0xd8
   17abc:      	ldr	r0, [sp, #0xc]
   17ac0:      	mov	r1, r7
   17ac4:      	add	sp, sp, #16
   17ac8:      	pop	{r4, r5, r6, r7, r8, r9, r10, r11}
   17acc:      	b	0x1711c <wlxs_input_group_notify_touch_frame+0x510> @ imm = #-0x9b8
   17ad0:      	ldr	r0, [r9, #0xc]
   17ad4:      	ldr	r1, [r4, #0xc]
   17ad8:      	cmp	r0, r1
   17adc:      	bne	0x179fc <wlxs_region_merge_rects+0x48> @ imm = #-0xe8
   17ae0:      	ldr	r1, [r4, #0x8]
   17ae4:      	ldr	r10, [r9, #0x8]
   17ae8:      	cmp	r3, r1
   17aec:      	beq	0x17af8 <wlxs_region_merge_rects+0x144> @ imm = #0x4
   17af0:      	cmp	r2, r10
   17af4:      	bne	0x179fc <wlxs_region_merge_rects+0x48> @ imm = #-0x100
   17af8:      	cmp	r3, r2
   17afc:      	strgt	r2, [r5, #-0xc]
   17b00:      	cmp	r1, r10
   17b04:      	strgt	r1, [r9, #0x8]
   17b08:      	b	0x17a74 <wlxs_region_merge_rects+0xc0> @ imm = #-0x9c
   17b0c:      	ldr	r3, [r9, #0xc]
   17b10:      	ldr	r0, [r4, #0x4]
   17b14:      	str	r3, [sp, #0x8]
   17b18:      	b	0x17a60 <wlxs_region_merge_rects+0xac> @ imm = #-0xc0

00017b1c <wlxs_region_intersect_region>:
   17b1c:      	push	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
   17b20:      	subs	r4, r1, #0
   17b24:      	sub	sp, sp, #44
   17b28:      	str	r0, [sp, #0xc]
   17b2c:      	beq	0x17cc0 <wlxs_region_intersect_region+0x1a4> @ imm = #0x18c
   17b30:      	ldr	r3, [sp, #0xc]
   17b34:      	cmp	r3, #0
   17b38:      	beq	0x17c9c <wlxs_region_intersect_region+0x180> @ imm = #0x15c
   17b3c:      	add	r0, sp, #28
   17b40:      	bl	0x1737c <wlxs_region_init> @ imm = #-0x7cc
   17b44:      	ldr	r2, [sp, #0xc]
   17b48:      	ldr	r11, [r4]
   17b4c:      	ldr	r1, [r4, #0x8]
   17b50:      	ldr	r0, [r2]
   17b54:      	lsr	r6, r11, #4
   17b58:      	str	r1, [sp, #0x14]
   17b5c:      	lsrs	r5, r0, #4
   17b60:      	ldr	r0, [r2, #0x8]
   17b64:      	str	r5, [sp, #0x8]
   17b68:      	beq	0x17c88 <wlxs_region_intersect_region+0x16c> @ imm = #0x118
   17b6c:      	mov	r10, #0
   17b70:      	mov	r7, r10
   17b74:      	cmp	r6, #0
   17b78:      	ble	0x17c40 <wlxs_region_intersect_region+0x124> @ imm = #0xc0
   17b7c:      	ldr	r4, [sp, #0x14]
   17b80:      	lsl	r8, r10, #4
   17b84:      	mov	r5, #0
   17b88:      	mov	r2, r6
   17b8c:      	mov	r11, r7
   17b90:      	str	r10, [sp, #0x10]
   17b94:      	add	r9, r0, r8
   17b98:      	ldr	lr, [r4, #0x8]
   17b9c:      	ldr	r7, [r0, r8]
   17ba0:      	ldr	r6, [r9, #0x8]
   17ba4:      	ldr	r12, [r4]
   17ba8:      	cmp	r6, lr
   17bac:      	movge	r6, lr
   17bb0:      	ldr	r10, [r9, #0x4]
   17bb4:      	cmp	r7, r12
   17bb8:      	movlt	r7, r12
   17bbc:      	ldr	r9, [r9, #0xc]
   17bc0:      	cmp	r6, r7
   17bc4:      	ldr	r3, [r4, #0x4]
   17bc8:      	ldr	r1, [r4, #0xc]
   17bcc:      	ble	0x17c24 <wlxs_region_intersect_region+0x108> @ imm = #0x50
   17bd0:      	cmp	r10, r3
   17bd4:      	movlt	r10, r3
   17bd8:      	cmp	r9, r1
   17bdc:      	movge	r9, r1
   17be0:      	cmp	r9, r10
   17be4:      	ble	0x17c24 <wlxs_region_intersect_region+0x108> @ imm = #0x38
   17be8:      	ldr	lr, [sp, #0x8]
   17bec:      	add	r11, r11, #1
   17bf0:      	ldr	r0, [sp, #0xc]
   17bf4:      	add	r12, r11, lr
   17bf8:      	stm	sp, {r2, r12}
   17bfc:      	mov	r1, r12
   17c00:      	bl	0x1711c <wlxs_input_group_notify_touch_frame+0x510> @ imm = #-0xaec
   17c04:      	ldr	r2, [sp, #0x4]
   17c08:      	sub	r12, r2, #-268435455
   17c0c:      	ldr	r2, [sp]
   17c10:      	add	r3, r0, r12, lsl #4
   17c14:      	str	r7, [r0, r12, lsl #4]
   17c18:      	str	r10, [r3, #0x4]
   17c1c:      	str	r6, [r3, #0x8]
   17c20:      	str	r9, [r3, #0xc]
   17c24:      	add	r5, r5, #1
   17c28:      	add	r4, r4, #16
   17c2c:      	cmp	r5, r2
   17c30:      	bne	0x17b94 <wlxs_region_intersect_region+0x78> @ imm = #-0xa4
   17c34:      	ldr	r10, [sp, #0x10]
   17c38:      	mov	r7, r11
   17c3c:      	mov	r6, r2
   17c40:      	ldr	r8, [sp, #0x8]
   17c44:      	add	r10, r10, #1
   17c48:      	cmp	r10, r8
   17c4c:      	bne	0x17b74 <wlxs_region_intersect_region+0x58> @ imm = #-0xe0
   17c50:      	cmp	r7, #0
   17c54:      	beq	0x17c88 <wlxs_region_intersect_region+0x16c> @ imm = #0x2c
   17c58:      	lsl	r2, r7, #4
   17c5c:      	add	r1, r0, r10, lsl #4
   17c60:      	str	r7, [sp, #0x4]
   17c64:      	bl	0xc974 <memmove@plt>    @ imm = #-0xb2f8
   17c68:      	ldr	r4, [sp, #0x4]
   17c6c:      	ldr	r0, [sp, #0xc]
   17c70:      	mov	r1, r4
   17c74:      	bl	0x1711c <wlxs_input_group_notify_touch_frame+0x510> @ imm = #-0xb60
   17c78:      	ldr	r0, [sp, #0xc]
   17c7c:      	bl	0x179b4 <wlxs_region_merge_rects> @ imm = #-0x2d0
   17c80:      	add	sp, sp, #44
   17c84:      	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}
   17c88:      	ldr	r0, [sp, #0xc]
   17c8c:      	mov	r1, #0
   17c90:      	bl	0x1711c <wlxs_input_group_notify_touch_frame+0x510> @ imm = #-0xb7c
   17c94:      	add	sp, sp, #44
   17c98:      	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}
   17c9c:      	ldr	r0, [pc, #0x40]         @ 0x17ce4 <wlxs_region_intersect_region+0x1c8>
   17ca0:      	mov	r2, #372
   17ca4:      	ldr	r9, [pc, #0x3c]         @ 0x17ce8 <wlxs_region_intersect_region+0x1cc>
   17ca8:      	ldr	r1, [pc, #0x3c]         @ 0x17cec <wlxs_region_intersect_region+0x1d0>
   17cac:      	add	r5, pc, r0
   17cb0:      	add	r3, r5, #184
   17cb4:      	add	r0, pc, r9
   17cb8:      	add	r1, pc, r1
   17cbc:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xb5fc
   17cc0:      	ldr	r11, [pc, #0x28]        @ 0x17cf0 <wlxs_region_intersect_region+0x1d4>
   17cc4:      	movw	r2, #0x173
   17cc8:      	ldr	r12, [pc, #0x24]        @ 0x17cf4 <wlxs_region_intersect_region+0x1d8>
   17ccc:      	ldr	r7, [pc, #0x24]         @ 0x17cf8 <wlxs_region_intersect_region+0x1dc>
   17cd0:      	add	lr, pc, r11
   17cd4:      	add	r0, pc, r12
   17cd8:      	add	r3, lr, #184
   17cdc:      	add	r1, pc, r7
   17ce0:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xb620
   17ce4:      	ldrdeq	r9, r10, [r0], -r8
   17ce8:      	andeq	r9, r0, r0, lsl #30
   17cec:      	ldrdeq	r9, r10, [r0], -r12
   17cf0:      	strheq	r9, [r0], -r4
   17cf4:      	ldrdeq	r9, r10, [r0], -r12
   17cf8:      	strheq	r9, [r0], -r8

00017cfc <wlxs_region_copy_intersection>:
   17cfc:      	push	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
   17d00:      	subs	r3, r0, #0
   17d04:      	sub	sp, sp, #12
   17d08:      	mov	r5, r1
   17d0c:      	mov	r4, r2
   17d10:      	str	r3, [sp, #0x4]
   17d14:      	beq	0x17dcc <wlxs_region_copy_intersection+0xd0> @ imm = #0xb0
   17d18:      	cmp	r1, #0
   17d1c:      	beq	0x17e14 <wlxs_region_copy_intersection+0x118> @ imm = #0xf0
   17d20:      	cmp	r2, #0
   17d24:      	beq	0x17df0 <wlxs_region_copy_intersection+0xf4> @ imm = #0xc4
   17d28:      	bl	0x174d8 <wlxs_region_clear> @ imm = #-0x858
   17d2c:      	ldr	r10, [r4]
   17d30:      	ldr	r4, [r4, #0x8]
   17d34:      	lsrs	r10, r10, #4
   17d38:      	movne	r6, #0
   17d3c:      	beq	0x17dbc <wlxs_region_copy_intersection+0xc0> @ imm = #0x78
   17d40:      	ldr	r8, [r4]
   17d44:      	ldr	r2, [r5]
   17d48:      	ldr	r7, [r4, #0x8]
   17d4c:      	ldr	r1, [r5, #0x8]
   17d50:      	cmp	r8, r2
   17d54:      	movlt	r8, r2
   17d58:      	ldr	r0, [r4, #0x4]
   17d5c:      	cmp	r7, r1
   17d60:      	movge	r7, r1
   17d64:      	ldr	r11, [r4, #0xc]
   17d68:      	cmp	r7, r8
   17d6c:      	ldr	r9, [r5, #0x4]
   17d70:      	ldr	r12, [r5, #0xc]
   17d74:      	ble	0x17dac <wlxs_region_copy_intersection+0xb0> @ imm = #0x30
   17d78:      	cmp	r0, r9
   17d7c:      	movge	r9, r0
   17d80:      	movlt	r9, r9
   17d84:      	cmp	r11, r12
   17d88:      	movge	r11, r12
   17d8c:      	cmp	r9, r11
   17d90:      	bge	0x17dac <wlxs_region_copy_intersection+0xb0> @ imm = #0x14
   17d94:      	ldr	r0, [sp, #0x4]
   17d98:      	mov	r1, #16
   17d9c:      	bl	0xc77c <wl_array_add@plt> @ imm = #-0xb628
   17da0:      	stm	r0, {r8, r9}
   17da4:      	str	r7, [r0, #0x8]
   17da8:      	str	r11, [r0, #0xc]
   17dac:      	add	r6, r6, #1
   17db0:      	add	r4, r4, #16
   17db4:      	cmp	r6, r10
   17db8:      	bne	0x17d40 <wlxs_region_copy_intersection+0x44> @ imm = #-0x80
   17dbc:      	ldr	r0, [sp, #0x4]
   17dc0:      	add	sp, sp, #12
   17dc4:      	pop	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
   17dc8:      	b	0x179b4 <wlxs_region_merge_rects> @ imm = #-0x41c
   17dcc:      	ldr	r2, [pc, #0x64]         @ 0x17e38 <wlxs_region_copy_intersection+0x13c>
   17dd0:      	ldr	r0, [pc, #0x64]         @ 0x17e3c <wlxs_region_copy_intersection+0x140>
   17dd4:      	ldr	r12, [pc, #0x64]        @ 0x17e40 <wlxs_region_copy_intersection+0x144>
   17dd8:      	add	r9, pc, r2
   17ddc:      	add	r0, pc, r0
   17de0:      	mov	r2, #464
   17de4:      	add	r3, r9, #216
   17de8:      	add	r1, pc, r12
   17dec:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xb72c
   17df0:      	ldr	r6, [pc, #0x4c]         @ 0x17e44 <wlxs_region_copy_intersection+0x148>
   17df4:      	movw	r2, #0x1d2
   17df8:      	ldr	lr, [pc, #0x48]         @ 0x17e48 <wlxs_region_copy_intersection+0x14c>
   17dfc:      	ldr	r5, [pc, #0x48]         @ 0x17e4c <wlxs_region_copy_intersection+0x150>
   17e00:      	add	r8, pc, r6
   17e04:      	add	r0, pc, lr
   17e08:      	add	r3, r8, #216
   17e0c:      	add	r1, pc, r5
   17e10:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xb750
   17e14:      	ldr	r3, [pc, #0x34]         @ 0x17e50 <wlxs_region_copy_intersection+0x154>
   17e18:      	movw	r2, #0x1d1
   17e1c:      	ldr	r7, [pc, #0x30]         @ 0x17e54 <wlxs_region_copy_intersection+0x158>
   17e20:      	ldr	r1, [pc, #0x30]         @ 0x17e58 <wlxs_region_copy_intersection+0x15c>
   17e24:      	add	r10, pc, r3
   17e28:      	add	r0, pc, r7
   17e2c:      	add	r3, r10, #216
   17e30:      	add	r1, pc, r1
   17e34:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xb774
   17e38:      	andeq	r9, r0, r12, lsr #23
   17e3c:      	ldrdeq	r9, r10, [r0], -r8
   17e40:      	andeq	r9, r0, r12, lsr #27
   17e44:      	andeq	r9, r0, r4, lsl #23
   17e48:      	andeq	r9, r0, r12, lsr #27
   17e4c:      	andeq	r9, r0, r8, lsl #27
   17e50:      	andeq	r9, r0, r0, ror #22
   17e54:      	andeq	r9, r0, r8, ror sp
   17e58:      	andeq	r9, r0, r4, ror #26

00017e5c <wlxs_region_union>:
   17e5c:      	cmp	r0, #0
   17e60:      	push	{r4, r5, r6, lr}
   17e64:      	mov	r4, r1
   17e68:      	mov	r5, r2
   17e6c:      	ldr	r12, [sp, #0x10]
   17e70:      	beq	0x17e94 <wlxs_region_union+0x38> @ imm = #0x1c
   17e74:      	cmp	r3, #0
   17e78:      	cmpne	r12, #0
   17e7c:      	popeq	{r4, r5, r6, pc}
   17e80:      	add	r5, r12, r2
   17e84:      	add	r3, r3, r1
   17e88:      	str	r5, [sp, #0x10]
   17e8c:      	pop	{r4, r5, r6, lr}
   17e90:      	b	0x1757c <wlxs_region_reset+0x98> @ imm = #-0x91c
   17e94:      	ldr	r3, [pc, #0x1c]         @ 0x17eb8 <wlxs_region_union+0x5c>
   17e98:      	mov	r2, #572
   17e9c:      	ldr	r0, [pc, #0x18]         @ 0x17ebc <wlxs_region_union+0x60>
   17ea0:      	ldr	r4, [pc, #0x18]         @ 0x17ec0 <wlxs_region_union+0x64>
   17ea4:      	add	r1, pc, r3
   17ea8:      	add	r3, r1, #248
   17eac:      	add	r0, pc, r0
   17eb0:      	add	r1, pc, r4
   17eb4:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xb7f4
   17eb8:      	andeq	r9, r0, r0, ror #21
   17ebc:      	ldrdeq	r7, r8, [r0], -r4
   17ec0:      	andeq	r9, r0, r4, ror #25

00017ec4 <wlxs_region_union_rect>:
   17ec4:      	cmp	r0, #0
   17ec8:      	str	lr, [sp, #-0x4]!
   17ecc:      	sub	sp, sp, #12
   17ed0:      	beq	0x17ef0 <wlxs_region_union_rect+0x2c> @ imm = #0x18
   17ed4:      	ldmib	r1, {r2, r3, r12}
   17ed8:      	ldr	lr, [r1]
   17edc:      	str	r12, [sp]
   17ee0:      	mov	r1, lr
   17ee4:      	bl	0x1757c <wlxs_region_reset+0x98> @ imm = #-0x970
   17ee8:      	add	sp, sp, #12
   17eec:      	ldr	pc, [sp], #4
   17ef0:      	ldr	r3, [pc, #0x1c]         @ 0x17f14 <wlxs_region_union_rect+0x50>
   17ef4:      	movw	r2, #0x247
   17ef8:      	ldr	r0, [pc, #0x18]         @ 0x17f18 <wlxs_region_union_rect+0x54>
   17efc:      	ldr	r12, [pc, #0x18]        @ 0x17f1c <wlxs_region_union_rect+0x58>
   17f00:      	add	r1, pc, r3
   17f04:      	add	r3, r1, #268
   17f08:      	add	r0, pc, r0
   17f0c:      	add	r1, pc, r12
   17f10:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xb850
   17f14:      	andeq	r9, r0, r4, lsl #21
   17f18:      	andeq	r7, r0, r8, ror r1
   17f1c:      	andeq	r9, r0, r8, lsl #25

00017f20 <wlxs_region_union_region>:
   17f20:      	cmp	r1, #0
   17f24:      	push	{r3, r4, r5, r6, r7, lr}
   17f28:      	mov	r6, r0
   17f2c:      	beq	0x17f6c <wlxs_region_union_region+0x4c> @ imm = #0x38
   17f30:      	cmp	r0, #0
   17f34:      	beq	0x17f90 <wlxs_region_union_region+0x70> @ imm = #0x54
   17f38:      	ldr	r7, [r1]
   17f3c:      	ldr	r5, [r1, #0x8]
   17f40:      	lsrs	r7, r7, #4
   17f44:      	popeq	{r3, r4, r5, r6, r7, pc}
   17f48:      	mov	r4, #0
   17f4c:      	mov	r1, r5
   17f50:      	add	r4, r4, #1
   17f54:      	mov	r0, r6
   17f58:      	add	r5, r5, #16
   17f5c:      	bl	0x17ec4 <wlxs_region_union_rect> @ imm = #-0xa0
   17f60:      	cmp	r4, r7
   17f64:      	bne	0x17f4c <wlxs_region_union_region+0x2c> @ imm = #-0x20
   17f68:      	pop	{r3, r4, r5, r6, r7, pc}
   17f6c:      	ldr	r2, [pc, #0x40]         @ 0x17fb4 <wlxs_region_union_region+0x94>
   17f70:      	ldr	r6, [pc, #0x40]         @ 0x17fb8 <wlxs_region_union_region+0x98>
   17f74:      	ldr	r12, [pc, #0x40]        @ 0x17fbc <wlxs_region_union_region+0x9c>
   17f78:      	add	r5, pc, r2
   17f7c:      	add	r0, pc, r6
   17f80:      	movw	r2, #0x24f
   17f84:      	add	r3, r5, #292
   17f88:      	add	r1, pc, r12
   17f8c:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xb8cc
   17f90:      	ldr	r3, [pc, #0x28]         @ 0x17fc0 <wlxs_region_union_region+0xa0>
   17f94:      	mov	r2, #592
   17f98:      	ldr	r0, [pc, #0x24]         @ 0x17fc4 <wlxs_region_union_region+0xa4>
   17f9c:      	ldr	r4, [pc, #0x24]         @ 0x17fc8 <wlxs_region_union_region+0xa8>
   17fa0:      	add	r1, pc, r3
   17fa4:      	add	r3, r1, #292
   17fa8:      	add	r0, pc, r0
   17fac:      	add	r1, pc, r4
   17fb0:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xb8f0
   17fb4:      	andeq	r9, r0, r12, lsl #20
   17fb8:      	andeq	r9, r0, r4, lsr r12
   17fbc:      	andeq	r9, r0, r12, lsl #24
   17fc0:      	andeq	r9, r0, r4, ror #19
   17fc4:      	andeq	r9, r0, r12, lsl #24
   17fc8:      	andeq	r9, r0, r8, ror #23

00017fcc <wlxs_region_subtract_rect>:
   17fcc:      	push	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
   17fd0:      	cmp	r0, #0
   17fd4:      	sub	sp, sp, #100
   17fd8:      	mov	r10, r1
   17fdc:      	str	r0, [sp, #0x1c]
   17fe0:      	beq	0x181fc <wlxs_region_subtract_rect+0x230> @ imm = #0x214
   17fe4:      	ldr	r9, [sp, #0x1c]
   17fe8:      	ldr	r3, [r9]
   17fec:      	ldr	r0, [r9, #0x8]
   17ff0:      	lsrs	r1, r3, #4
   17ff4:      	str	r1, [sp, #0x14]
   17ff8:      	str	r0, [sp, #0x8]
   17ffc:      	beq	0x18154 <wlxs_region_subtract_rect+0x188> @ imm = #0x150
   18000:      	add	r2, sp, #32
   18004:      	mov	r11, #0
   18008:      	str	r2, [sp, #0x4]
   1800c:      	b	0x18118 <wlxs_region_subtract_rect+0x14c> @ imm = #0x104
   18010:      	ldr	r8, [r4, #0x4]
   18014:      	cmp	r7, r8
   18018:      	ble	0x18144 <wlxs_region_subtract_rect+0x178> @ imm = #0x124
   1801c:      	ldr	r9, [r4, #0x8]
   18020:      	ldr	r3, [sp, #0xc]
   18024:      	cmp	r3, r9
   18028:      	str	r9, [sp, #0x18]
   1802c:      	bge	0x18144 <wlxs_region_subtract_rect+0x178> @ imm = #0x110
   18030:      	ldr	r0, [r4, #0xc]
   18034:      	ldr	r1, [sp]
   18038:      	cmp	r1, r0
   1803c:      	str	r0, [sp, #0x10]
   18040:      	bge	0x18144 <wlxs_region_subtract_rect+0x178> @ imm = #0xfc
   18044:      	ldr	r2, [sp, #0xc]
   18048:      	ldr	r9, [sp]
   1804c:      	cmp	r2, r6
   18050:      	ble	0x1815c <wlxs_region_subtract_rect+0x190> @ imm = #0x104
   18054:      	cmp	r9, r8
   18058:      	bgt	0x1819c <wlxs_region_subtract_rect+0x1d0> @ imm = #0x13c
   1805c:      	ldr	r1, [sp, #0x10]
   18060:      	mov	r12, #0
   18064:      	cmp	r7, r1
   18068:      	blt	0x181c0 <wlxs_region_subtract_rect+0x1f4> @ imm = #0x150
   1806c:      	ldr	r7, [sp, #0xc]
   18070:      	cmp	r7, r6
   18074:      	ble	0x18098 <wlxs_region_subtract_rect+0xcc> @ imm = #0x1c
   18078:      	add	r3, sp, #32
   1807c:      	ldr	r0, [sp, #0x10]
   18080:      	str	r6, [r3, r12, lsl #4]
   18084:      	add	r6, r3, r12, lsl #4
   18088:      	add	r12, r12, #1
   1808c:      	str	r8, [r6, #0x4]
   18090:      	str	r7, [r6, #0x8]
   18094:      	str	r0, [r6, #0xc]
   18098:      	ldr	r1, [sp, #0x18]
   1809c:      	cmp	r5, r1
   180a0:      	bge	0x181f0 <wlxs_region_subtract_rect+0x224> @ imm = #0x148
   180a4:      	add	r2, sp, #32
   180a8:      	add	lr, r2, r12, lsl #4
   180ac:      	str	r5, [r2, r12, lsl #4]
   180b0:      	add	r12, r12, #1
   180b4:      	ldr	r5, [sp, #0x10]
   180b8:      	str	r8, [lr, #0x4]
   180bc:      	str	r1, [lr, #0x8]
   180c0:      	str	r5, [lr, #0xc]
   180c4:      	lsl	r8, r12, #4
   180c8:      	ldr	r12, [sp, #0x14]
   180cc:      	ldr	r0, [sp, #0x1c]
   180d0:      	mov	r1, r11
   180d4:      	sub	r4, r12, #1
   180d8:      	str	r4, [sp, #0x14]
   180dc:      	bl	0x174fc <wlxs_region_reset+0x18> @ imm = #-0xbe8
   180e0:      	mov	r1, r8
   180e4:      	ldr	r0, [sp, #0x1c]
   180e8:      	bl	0xc77c <wl_array_add@plt> @ imm = #-0xb974
   180ec:      	cmp	r0, #0
   180f0:      	beq	0x181e0 <wlxs_region_subtract_rect+0x214> @ imm = #0xe8
   180f4:      	mov	r2, r8
   180f8:      	add	r1, sp, #32
   180fc:      	bl	0xc7f4 <memcpy@plt>     @ imm = #-0xb910
   18100:      	ldr	r9, [sp, #0x1c]
   18104:      	ldr	r7, [r9, #0x8]
   18108:      	str	r7, [sp, #0x8]
   1810c:      	ldr	r3, [sp, #0x14]
   18110:      	cmp	r3, r11
   18114:      	ble	0x18154 <wlxs_region_subtract_rect+0x188> @ imm = #0x38
   18118:      	ldr	r6, [sp, #0x8]
   1811c:      	ldr	r5, [r10, #0x8]
   18120:      	add	r4, r6, r11, lsl #4
   18124:      	ldr	r7, [r10]
   18128:      	ldr	r6, [r6, r11, lsl #4]
   1812c:      	ldr	r8, [r10, #0x4]
   18130:      	cmp	r5, r6
   18134:      	str	r7, [sp, #0xc]
   18138:      	ldr	r7, [r10, #0xc]
   1813c:      	str	r8, [sp]
   18140:      	bgt	0x18010 <wlxs_region_subtract_rect+0x44> @ imm = #-0x138
   18144:      	ldr	r3, [sp, #0x14]
   18148:      	add	r11, r11, #1
   1814c:      	cmp	r3, r11
   18150:      	bgt	0x18118 <wlxs_region_subtract_rect+0x14c> @ imm = #-0x40
   18154:      	add	sp, sp, #100
   18158:      	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}
   1815c:      	cmp	r9, r8
   18160:      	bgt	0x1819c <wlxs_region_subtract_rect+0x1d0> @ imm = #0x34
   18164:      	ldr	r0, [sp, #0x18]
   18168:      	cmp	r5, r0
   1816c:      	blt	0x1805c <wlxs_region_subtract_rect+0x90> @ imm = #-0x118
   18170:      	ldr	r2, [sp, #0x10]
   18174:      	cmp	r7, r2
   18178:      	movlt	r12, #0
   1817c:      	blt	0x181c0 <wlxs_region_subtract_rect+0x1f4> @ imm = #0x3c
   18180:      	ldr	r12, [sp, #0x14]
   18184:      	mov	r1, r11
   18188:      	ldr	r0, [sp, #0x1c]
   1818c:      	sub	lr, r12, #1
   18190:      	str	lr, [sp, #0x14]
   18194:      	bl	0x174fc <wlxs_region_reset+0x18> @ imm = #-0xca0
   18198:      	b	0x1810c <wlxs_region_subtract_rect+0x140> @ imm = #-0x94
   1819c:      	ldm	r4, {r0, r1, r2, r3}
   181a0:      	mov	r12, #1
   181a4:      	ldr	r9, [sp, #0x4]
   181a8:      	ldr	r8, [sp]
   181ac:      	stm	r9, {r0, r1, r2, r3}
   181b0:      	ldr	r1, [sp, #0x10]
   181b4:      	str	r8, [sp, #0x2c]
   181b8:      	cmp	r7, r1
   181bc:      	bge	0x1806c <wlxs_region_subtract_rect+0xa0> @ imm = #-0x158
   181c0:      	ldm	r4, {r0, r1, r2, r3}
   181c4:      	add	r4, sp, #32
   181c8:      	add	r9, r4, r12, lsl #4
   181cc:      	str	r7, [sp, #0x10]
   181d0:      	add	r12, r12, #1
   181d4:      	stm	r9, {r0, r1, r2, r3}
   181d8:      	str	r7, [r9, #0x4]
   181dc:      	b	0x1806c <wlxs_region_subtract_rect+0xa0> @ imm = #-0x178
   181e0:      	ldr	r10, [pc, #0x38]        @ 0x18220 <wlxs_region_subtract_rect+0x254>
   181e4:      	movw	r1, #0x272
   181e8:      	add	r0, pc, r10
   181ec:      	bl	0x1e97c <oom_abort>     @ imm = #0x6788
   181f0:      	cmp	r12, #0
   181f4:      	bne	0x180c4 <wlxs_region_subtract_rect+0xf8> @ imm = #-0x138
   181f8:      	b	0x18144 <wlxs_region_subtract_rect+0x178> @ imm = #-0xbc
   181fc:      	ldr	r6, [pc, #0x20]         @ 0x18224 <wlxs_region_subtract_rect+0x258>
   18200:      	movw	r2, #0x25f
   18204:      	ldr	r0, [pc, #0x1c]         @ 0x18228 <wlxs_region_subtract_rect+0x25c>
   18208:      	ldr	r11, [pc, #0x1c]        @ 0x1822c <wlxs_region_subtract_rect+0x260>
   1820c:      	add	r1, pc, r6
   18210:      	add	r3, r1, #320
   18214:      	add	r0, pc, r0
   18218:      	add	r1, pc, r11
   1821c:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xbb5c
   18220:      	andeq	r9, r0, r12, lsr #19
   18224:      	andeq	r9, r0, r8, ror r7
   18228:      	andeq	r6, r0, r12, ror #28
   1822c:      	andeq	r9, r0, r12, ror r9

00018230 <wlxs_region_subtract>:
   18230:      	cmp	r0, #0
   18234:      	mov	r12, r1
   18238:      	str	lr, [sp, #-0x4]!
   1823c:      	sub	sp, sp, #20
   18240:      	beq	0x18268 <wlxs_region_subtract+0x38> @ imm = #0x20
   18244:      	ldr	lr, [sp, #0x18]
   18248:      	mov	r1, sp
   1824c:      	add	r3, r12, r3
   18250:      	str	r12, [sp]
   18254:      	add	r12, r2, lr
   18258:      	stmib	sp, {r2, r3, r12}
   1825c:      	bl	0x17fcc <wlxs_region_subtract_rect> @ imm = #-0x298
   18260:      	add	sp, sp, #20
   18264:      	ldr	pc, [sp], #4
   18268:      	ldr	r3, [pc, #0x1c]         @ 0x1828c <wlxs_region_subtract+0x5c>
   1826c:      	movw	r2, #0x281
   18270:      	ldr	r0, [pc, #0x18]         @ 0x18290 <wlxs_region_subtract+0x60>
   18274:      	ldr	r12, [pc, #0x18]        @ 0x18294 <wlxs_region_subtract+0x64>
   18278:      	add	r1, pc, r3
   1827c:      	add	r3, r1, #348
   18280:      	add	r0, pc, r0
   18284:      	add	r1, pc, r12
   18288:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xbbc8
   1828c:      	andeq	r9, r0, r12, lsl #14
   18290:      	andeq	r6, r0, r0, lsl #28
   18294:      	andeq	r9, r0, r0, lsl r9

00018298 <wlxs_region_copy_inversion>:
   18298:      	push	{r4, r5, r6, r7, r8, lr}
   1829c:      	subs	r6, r0, #0
   182a0:      	sub	sp, sp, #8
   182a4:      	mov	r4, r1
   182a8:      	mov	r8, r2
   182ac:      	beq	0x183bc <wlxs_region_copy_inversion+0x124> @ imm = #0x108
   182b0:      	cmp	r1, #0
   182b4:      	beq	0x18398 <wlxs_region_copy_inversion+0x100> @ imm = #0xdc
   182b8:      	cmp	r2, #0
   182bc:      	beq	0x18374 <wlxs_region_copy_inversion+0xdc> @ imm = #0xb0
   182c0:      	bl	0x174d8 <wlxs_region_clear> @ imm = #-0xdf0
   182c4:      	mov	r0, r4
   182c8:      	bl	0x171ec <wlxs_rect_is_empty> @ imm = #-0x10e4
   182cc:      	subs	r5, r0, #0
   182d0:      	beq	0x182dc <wlxs_region_copy_inversion+0x44> @ imm = #0x4
   182d4:      	add	sp, sp, #8
   182d8:      	pop	{r4, r5, r6, r7, r8, pc}
   182dc:      	mov	r1, r4
   182e0:      	mov	r0, r6
   182e4:      	bl	0x17ec4 <wlxs_region_union_rect> @ imm = #-0x428
   182e8:      	ldr	r7, [r8]
   182ec:      	ldr	r4, [r8, #0x8]
   182f0:      	lsrs	r8, r7, #4
   182f4:      	beq	0x18340 <wlxs_region_copy_inversion+0xa8> @ imm = #0x44
   182f8:      	mov	r0, r4
   182fc:      	bl	0x171ec <wlxs_rect_is_empty> @ imm = #-0x1118
   18300:      	cmp	r0, #0
   18304:      	bne	0x18350 <wlxs_region_copy_inversion+0xb8> @ imm = #0x44
   18308:      	ldr	r12, [r4, #0x4]
   1830c:      	add	r5, r5, #1
   18310:      	ldr	r1, [r4]
   18314:      	mov	r0, r6
   18318:      	ldr	r3, [r4, #0x8]
   1831c:      	add	r4, r4, #16
   18320:      	ldr	lr, [r4, #-0x4]
   18324:      	mov	r2, r12
   18328:      	rsb	r3, r1, r3
   1832c:      	rsb	r7, r12, lr
   18330:      	str	r7, [sp]
   18334:      	bl	0x18230 <wlxs_region_subtract> @ imm = #-0x10c
   18338:      	cmp	r5, r8
   1833c:      	bne	0x182f8 <wlxs_region_copy_inversion+0x60> @ imm = #-0x4c
   18340:      	mov	r0, r6
   18344:      	add	sp, sp, #8
   18348:      	pop	{r4, r5, r6, r7, r8, lr}
   1834c:      	b	0x179b4 <wlxs_region_merge_rects> @ imm = #-0x9a0
   18350:      	ldr	r0, [pc, #0x88]         @ 0x183e0 <wlxs_region_copy_inversion+0x148>
   18354:      	movw	r2, #0x1f9
   18358:      	ldr	r6, [pc, #0x84]         @ 0x183e4 <wlxs_region_copy_inversion+0x14c>
   1835c:      	ldr	r8, [pc, #0x84]         @ 0x183e8 <wlxs_region_copy_inversion+0x150>
   18360:      	add	r1, pc, r0
   18364:      	add	r3, r1, #372
   18368:      	add	r0, pc, r6
   1836c:      	add	r1, pc, r8
   18370:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xbcb0
   18374:      	ldr	r2, [pc, #0x70]         @ 0x183ec <wlxs_region_copy_inversion+0x154>
   18378:      	ldr	r12, [pc, #0x70]        @ 0x183f0 <wlxs_region_copy_inversion+0x158>
   1837c:      	ldr	lr, [pc, #0x70]         @ 0x183f4 <wlxs_region_copy_inversion+0x15c>
   18380:      	add	r5, pc, r2
   18384:      	add	r0, pc, r12
   18388:      	mov	r2, #492
   1838c:      	add	r3, r5, #372
   18390:      	add	r1, pc, lr
   18394:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xbcd4
   18398:      	ldr	r3, [pc, #0x58]         @ 0x183f8 <wlxs_region_copy_inversion+0x160>
   1839c:      	movw	r2, #0x1eb
   183a0:      	ldr	r4, [pc, #0x54]         @ 0x183fc <wlxs_region_copy_inversion+0x164>
   183a4:      	ldr	r1, [pc, #0x54]         @ 0x18400 <wlxs_region_copy_inversion+0x168>
   183a8:      	add	r7, pc, r3
   183ac:      	add	r0, pc, r4
   183b0:      	add	r3, r7, #372
   183b4:      	add	r1, pc, r1
   183b8:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xbcf8
   183bc:      	ldr	r0, [pc, #0x40]         @ 0x18404 <wlxs_region_copy_inversion+0x16c>
   183c0:      	movw	r2, #0x1ea
   183c4:      	ldr	r8, [pc, #0x3c]         @ 0x18408 <wlxs_region_copy_inversion+0x170>
   183c8:      	ldr	r5, [pc, #0x3c]         @ 0x1840c <wlxs_region_copy_inversion+0x174>
   183cc:      	add	r6, pc, r0
   183d0:      	add	r3, r6, #372
   183d4:      	add	r0, pc, r8
   183d8:      	add	r1, pc, r5
   183dc:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xbd1c
   183e0:      	andeq	r9, r0, r4, lsr #12
   183e4:      	andeq	r9, r0, r0, asr r8
   183e8:      	andeq	r9, r0, r8, lsr #16
   183ec:      	andeq	r9, r0, r4, lsl #12
   183f0:      	andeq	r9, r0, r12, lsr #16
   183f4:      	andeq	r9, r0, r4, lsl #16
   183f8:      	ldrdeq	r9, r10, [r0], -r12
   183fc:      	strdeq	r9, r10, [r0], -r4
   18400:      	andeq	r9, r0, r0, ror #15
   18404:      	strheq	r9, [r0], -r8
   18408:      	andeq	r9, r0, r0, ror #15
   1840c:      	strheq	r9, [r0], -r12

00018410 <wlxs_region_subtract_region>:
   18410:      	cmp	r1, #0
   18414:      	push	{r3, r4, r5, r6, r7, lr}
   18418:      	mov	r6, r0
   1841c:      	beq	0x1845c <wlxs_region_subtract_region+0x4c> @ imm = #0x38
   18420:      	cmp	r0, #0
   18424:      	beq	0x18480 <wlxs_region_subtract_region+0x70> @ imm = #0x54
   18428:      	ldr	r7, [r1]
   1842c:      	ldr	r5, [r1, #0x8]
   18430:      	lsrs	r7, r7, #4
   18434:      	popeq	{r3, r4, r5, r6, r7, pc}
   18438:      	mov	r4, #0
   1843c:      	mov	r1, r5
   18440:      	add	r4, r4, #1
   18444:      	mov	r0, r6
   18448:      	add	r5, r5, #16
   1844c:      	bl	0x17fcc <wlxs_region_subtract_rect> @ imm = #-0x488
   18450:      	cmp	r4, r7
   18454:      	bne	0x1843c <wlxs_region_subtract_region+0x2c> @ imm = #-0x20
   18458:      	pop	{r3, r4, r5, r6, r7, pc}
   1845c:      	ldr	r2, [pc, #0x40]         @ 0x184a4 <wlxs_region_subtract_region+0x94>
   18460:      	ldr	r6, [pc, #0x40]         @ 0x184a8 <wlxs_region_subtract_region+0x98>
   18464:      	ldr	r12, [pc, #0x40]        @ 0x184ac <wlxs_region_subtract_region+0x9c>
   18468:      	add	r5, pc, r2
   1846c:      	add	r0, pc, r6
   18470:      	movw	r2, #0x28b
   18474:      	add	r3, r5, #400
   18478:      	add	r1, pc, r12
   1847c:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xbdbc
   18480:      	ldr	r3, [pc, #0x28]         @ 0x184b0 <wlxs_region_subtract_region+0xa0>
   18484:      	mov	r2, #652
   18488:      	ldr	r0, [pc, #0x24]         @ 0x184b4 <wlxs_region_subtract_region+0xa4>
   1848c:      	ldr	r4, [pc, #0x24]         @ 0x184b8 <wlxs_region_subtract_region+0xa8>
   18490:      	add	r1, pc, r3
   18494:      	add	r3, r1, #400
   18498:      	add	r0, pc, r0
   1849c:      	add	r1, pc, r4
   184a0:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xbde0
   184a4:      	andeq	r9, r0, r12, lsl r5
   184a8:      	andeq	r9, r0, r4, asr #14
   184ac:      	andeq	r9, r0, r12, lsl r7
   184b0:      	strdeq	r9, r10, [r0], -r4
   184b4:      	andeq	r9, r0, r12, lsl r7
   184b8:      	strdeq	r9, r10, [r0], -r8

000184bc <wlxs_region_rectangles>:
   184bc:      	cmp	r0, #0
   184c0:      	push	{r3, lr}
   184c4:      	beq	0x184e4 <wlxs_region_rectangles+0x28> @ imm = #0x18
   184c8:      	cmp	r1, #0
   184cc:      	beq	0x18508 <wlxs_region_rectangles+0x4c> @ imm = #0x34
   184d0:      	ldr	r3, [r0]
   184d4:      	ldr	r0, [r0, #0x8]
   184d8:      	lsr	r2, r3, #4
   184dc:      	str	r2, [r1]
   184e0:      	pop	{r3, pc}
   184e4:      	ldr	r3, [pc, #0x40]         @ 0x1852c <wlxs_region_rectangles+0x70>
   184e8:      	movw	r2, #0x29a
   184ec:      	ldr	r0, [pc, #0x3c]         @ 0x18530 <wlxs_region_rectangles+0x74>
   184f0:      	ldr	r12, [pc, #0x3c]        @ 0x18534 <wlxs_region_rectangles+0x78>
   184f4:      	add	r1, pc, r3
   184f8:      	add	r3, r1, #428
   184fc:      	add	r0, pc, r0
   18500:      	add	r1, pc, r12
   18504:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xbe44
   18508:      	ldr	r0, [pc, #0x28]         @ 0x18538 <wlxs_region_rectangles+0x7c>
   1850c:      	mov	r2, #219
   18510:      	ldr	r12, [pc, #0x24]        @ 0x1853c <wlxs_region_rectangles+0x80>
   18514:      	ldr	lr, [pc, #0x24]         @ 0x18540 <wlxs_region_rectangles+0x84>
   18518:      	add	r1, pc, r0
   1851c:      	add	r3, r1, #452
   18520:      	add	r0, pc, r12
   18524:      	add	r1, pc, lr
   18528:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xbe68
   1852c:      	muleq	r0, r0, r4
   18530:      	andeq	r6, r0, r4, lsl #23
   18534:      	muleq	r0, r4, r6
   18538:      	andeq	r9, r0, r12, ror #8
   1853c:      	strheq	r9, [r0], -r0
   18540:      	andeq	r9, r0, r0, ror r6

00018544 <wlxs_region_empty>:
   18544:      	cmp	r0, #0
   18548:      	push	{r3, lr}
   1854c:      	beq	0x18560 <wlxs_region_empty+0x1c> @ imm = #0xc
   18550:      	ldr	r0, [r0]
   18554:      	rsbs	r0, r0, #1
   18558:      	movlo	r0, #0
   1855c:      	pop	{r3, pc}
   18560:      	ldr	r3, [pc, #0x1c]         @ 0x18584 <wlxs_region_empty+0x40>
   18564:      	movw	r2, #0x2a2
   18568:      	ldr	r12, [pc, #0x18]        @ 0x18588 <wlxs_region_empty+0x44>
   1856c:      	ldr	lr, [pc, #0x18]         @ 0x1858c <wlxs_region_empty+0x48>
   18570:      	add	r1, pc, r3
   18574:      	add	r3, r1, #472
   18578:      	add	r0, pc, r12
   1857c:      	add	r1, pc, lr
   18580:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xbec0
   18584:      	andeq	r9, r0, r4, lsl r4
   18588:      	andeq	r6, r0, r8, lsl #22
   1858c:      	andeq	r9, r0, r8, lsl r6

00018590 <wlxs_bounding_rect>:
   18590:      	cmp	r0, #0
   18594:      	push	{r3, r4, r5, r6, r7, lr}
   18598:      	beq	0x1867c <wlxs_bounding_rect+0xec> @ imm = #0xdc
   1859c:      	cmp	r2, #0
   185a0:      	beq	0x186c4 <wlxs_bounding_rect+0x134> @ imm = #0x11c
   185a4:      	cmp	r1, #0
   185a8:      	ble	0x186a0 <wlxs_bounding_rect+0x110> @ imm = #0xf0
   185ac:      	cmp	r1, #1
   185b0:      	ldm	r2, {r4, r12}
   185b4:      	beq	0x18670 <wlxs_bounding_rect+0xe0> @ imm = #0xb4
   185b8:      	add	r7, r2, r1, lsl #3
   185bc:      	mov	r5, r12
   185c0:      	sub	r7, r7, #8
   185c4:      	mov	r6, r4
   185c8:      	ldr	r1, [r2, #0x8]
   185cc:      	add	r2, r2, #8
   185d0:      	ldr	r3, [r2, #0x4]
   185d4:      	cmp	r6, r1
   185d8:      	movge	r6, r1
   185dc:      	cmp	r4, r1
   185e0:      	movlt	r4, r1
   185e4:      	cmp	r5, r3
   185e8:      	movge	r5, r3
   185ec:      	cmp	r12, r3
   185f0:      	movlt	r12, r3
   185f4:      	cmp	r2, r7
   185f8:      	bne	0x185c8 <wlxs_bounding_rect+0x38> @ imm = #-0x38
   185fc:      	cmp	r6, #0
   18600:      	suble	r6, r6, #255
   18604:      	add	r2, r6, #255
   18608:      	cmp	r6, #0
   1860c:      	movlt	r6, r2
   18610:      	cmp	r5, #0
   18614:      	suble	r5, r5, #255
   18618:      	asr	r6, r6, #8
   1861c:      	cmp	r5, #0
   18620:      	add	r1, r5, #255
   18624:      	str	r6, [r0]
   18628:      	movlt	r5, r1
   1862c:      	cmp	r4, #0
   18630:      	addgt	r4, r4, #255
   18634:      	asr	r5, r5, #8
   18638:      	cmp	r4, #0
   1863c:      	add	r3, r4, #255
   18640:      	str	r5, [r0, #0x4]
   18644:      	movlt	r4, r3
   18648:      	cmp	r12, #0
   1864c:      	addgt	r12, r12, #255
   18650:      	asr	r4, r4, #8
   18654:      	add	r2, r12, #255
   18658:      	cmp	r12, #0
   1865c:      	str	r4, [r0, #0x8]
   18660:      	movlt	r12, r2
   18664:      	asr	r12, r12, #8
   18668:      	str	r12, [r0, #0xc]
   1866c:      	pop	{r3, r4, r5, r6, r7, pc}
   18670:      	mov	r5, r12
   18674:      	mov	r6, r4
   18678:      	b	0x185fc <wlxs_bounding_rect+0x6c> @ imm = #-0x84
   1867c:      	ldr	r3, [pc, #0x64]         @ 0x186e8 <wlxs_bounding_rect+0x158>
   18680:      	movw	r2, #0x2ad
   18684:      	ldr	r0, [pc, #0x60]         @ 0x186ec <wlxs_bounding_rect+0x15c>
   18688:      	ldr	lr, [pc, #0x60]         @ 0x186f0 <wlxs_bounding_rect+0x160>
   1868c:      	add	r4, pc, r3
   18690:      	add	r0, pc, r0
   18694:      	add	r3, r4, #492
   18698:      	add	r1, pc, lr
   1869c:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xbfdc
   186a0:      	ldr	r0, [pc, #0x4c]         @ 0x186f4 <wlxs_bounding_rect+0x164>
   186a4:      	movw	r2, #0x2af
   186a8:      	ldr	lr, [pc, #0x48]         @ 0x186f8 <wlxs_bounding_rect+0x168>
   186ac:      	ldr	r5, [pc, #0x48]         @ 0x186fc <wlxs_bounding_rect+0x16c>
   186b0:      	add	r4, pc, r0
   186b4:      	add	r3, r4, #492
   186b8:      	add	r0, pc, lr
   186bc:      	add	r1, pc, r5
   186c0:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xc000
   186c4:      	ldr	r6, [pc, #0x34]         @ 0x18700 <wlxs_bounding_rect+0x170>
   186c8:      	movw	r2, #0x2ae
   186cc:      	ldr	r1, [pc, #0x30]         @ 0x18704 <wlxs_bounding_rect+0x174>
   186d0:      	ldr	r12, [pc, #0x30]        @ 0x18708 <wlxs_bounding_rect+0x178>
   186d4:      	add	r7, pc, r6
   186d8:      	add	r0, pc, r1
   186dc:      	add	r3, r7, #492
   186e0:      	add	r1, pc, r12
   186e4:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xc024
   186e8:      	strdeq	r9, r10, [r0], -r8
   186ec:      	andeq	r8, r0, r0, lsr #25
   186f0:      	strdeq	r9, r10, [r0], -r12
   186f4:      	ldrdeq	r9, r10, [r0], -r4
   186f8:      	andeq	r8, r0, r8, ror sp
   186fc:      	ldrdeq	r9, r10, [r0], -r8
   18700:      	strheq	r9, [r0], -r0
   18704:      	andeq	r9, r0, r4, lsl #10
   18708:      	strheq	r9, [r0], -r4

0001870c <wlxs_inner_rect>:
   1870c:      	push	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
   18710:      	cmp	r0, #0
   18714:      	sub	sp, sp, #28
   18718:      	str	r0, [sp, #0x14]
   1871c:      	beq	0x188ac <wlxs_inner_rect+0x1a0> @ imm = #0x188
   18720:      	cmp	r2, #0
   18724:      	beq	0x188f4 <wlxs_inner_rect+0x1e8> @ imm = #0x1c8
   18728:      	cmp	r1, #0
   1872c:      	ble	0x188d0 <wlxs_inner_rect+0x1c4> @ imm = #0x19c
   18730:      	ldr	r7, [r2]
   18734:      	cmp	r1, #1
   18738:      	ldr	r8, [r2, #0x4]
   1873c:      	rsb	r6, r7, #0
   18740:      	rsb	r6, r8, r6
   18744:      	rsb	r5, r8, r7
   18748:      	rsb	r4, r7, r8
   1874c:      	add	r12, r7, r8
   18750:      	beq	0x18890 <wlxs_inner_rect+0x184> @ imm = #0x138
   18754:      	add	r9, r2, r1, lsl #3
   18758:      	mov	r11, r7
   1875c:      	sub	r9, r9, #8
   18760:      	mov	r10, r7
   18764:      	str	r8, [sp, #0x10]
   18768:      	str	r8, [sp, #0xc]
   1876c:      	str	r7, [sp, #0x8]
   18770:      	str	r8, [sp, #0x4]
   18774:      	ldr	r3, [r2, #0x8]
   18778:      	add	r2, r2, #8
   1877c:      	ldr	r1, [r2, #0x4]
   18780:      	rsb	r0, r3, #0
   18784:      	rsb	r0, r1, r0
   18788:      	cmp	r0, r6
   1878c:      	strgt	r1, [sp, #0x10]
   18790:      	movgt	r6, r0
   18794:      	rsb	r0, r1, r3
   18798:      	movgt	r11, r3
   1879c:      	cmp	r0, r5
   187a0:      	movgt	r5, r0
   187a4:      	rsb	r0, r3, r1
   187a8:      	movgt	r8, r1
   187ac:      	movgt	r7, r3
   187b0:      	cmp	r0, r4
   187b4:      	strgt	r1, [sp, #0xc]
   187b8:      	movgt	r4, r0
   187bc:      	add	r0, r3, r1
   187c0:      	movgt	r10, r3
   187c4:      	cmp	r0, r12
   187c8:      	stmibgt	sp, {r1, r3}
   187cc:      	movgt	r12, r0
   187d0:      	cmp	r2, r9
   187d4:      	bne	0x18774 <wlxs_inner_rect+0x68> @ imm = #-0x68
   187d8:      	cmp	r10, r11
   187dc:      	movlt	r10, r11
   187e0:      	ldr	r2, [sp, #0x10]
   187e4:      	cmp	r10, #0
   187e8:      	ldr	r5, [sp, #0x8]
   187ec:      	addgt	r10, r10, #255
   187f0:      	cmp	r8, r2
   187f4:      	movlt	r8, r2
   187f8:      	add	r3, r10, #255
   187fc:      	cmp	r10, #0
   18800:      	ldr	r11, [sp, #0xc]
   18804:      	movlt	r10, r3
   18808:      	cmp	r8, #0
   1880c:      	addgt	r8, r8, #255
   18810:      	cmp	r7, r5
   18814:      	movge	r7, r5
   18818:      	add	r4, r8, #255
   1881c:      	cmp	r8, #0
   18820:      	asr	r1, r10, #8
   18824:      	ldr	r10, [sp, #0x4]
   18828:      	movlt	r8, r4
   1882c:      	cmp	r7, #0
   18830:      	suble	r7, r7, #255
   18834:      	cmp	r11, r10
   18838:      	movge	r11, r10
   1883c:      	add	r9, r7, #255
   18840:      	cmp	r7, #0
   18844:      	ldr	r6, [sp, #0x14]
   18848:      	asr	r8, r8, #8
   1884c:      	movlt	r7, r9
   18850:      	cmp	r11, #0
   18854:      	suble	r11, r11, #255
   18858:      	ldr	r12, [sp, #0x14]
   1885c:      	str	r1, [r6]
   18860:      	add	r2, r11, #255
   18864:      	ldr	r0, [sp, #0x14]
   18868:      	cmp	r11, #0
   1886c:      	ldr	r1, [sp, #0x14]
   18870:      	asr	r7, r7, #8
   18874:      	movlt	r11, r2
   18878:      	str	r8, [r12, #0x4]
   1887c:      	asr	r3, r11, #8
   18880:      	str	r7, [r0, #0x8]
   18884:      	str	r3, [r1, #0xc]
   18888:      	add	sp, sp, #28
   1888c:      	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}
   18890:      	mov	r11, r7
   18894:      	str	r8, [sp, #0x10]
   18898:      	mov	r10, r7
   1889c:      	str	r8, [sp, #0xc]
   188a0:      	str	r7, [sp, #0x8]
   188a4:      	str	r8, [sp, #0x4]
   188a8:      	b	0x187d8 <wlxs_inner_rect+0xcc> @ imm = #-0xd8
   188ac:      	ldr	r9, [pc, #0x64]         @ 0x18918 <wlxs_inner_rect+0x20c>
   188b0:      	movw	r2, #0x2d5
   188b4:      	ldr	r0, [pc, #0x60]         @ 0x1891c <wlxs_inner_rect+0x210>
   188b8:      	ldr	r1, [pc, #0x60]         @ 0x18920 <wlxs_inner_rect+0x214>
   188bc:      	add	r7, pc, r9
   188c0:      	add	r0, pc, r0
   188c4:      	add	r3, r7, #512
   188c8:      	add	r1, pc, r1
   188cc:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xc20c
   188d0:      	ldr	lr, [pc, #0x4c]         @ 0x18924 <wlxs_inner_rect+0x218>
   188d4:      	movw	r2, #0x2d7
   188d8:      	ldr	r5, [pc, #0x48]         @ 0x18928 <wlxs_inner_rect+0x21c>
   188dc:      	ldr	r4, [pc, #0x48]         @ 0x1892c <wlxs_inner_rect+0x220>
   188e0:      	add	r6, pc, lr
   188e4:      	add	r0, pc, r5
   188e8:      	add	r3, r6, #512
   188ec:      	add	r1, pc, r4
   188f0:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xc230
   188f4:      	ldr	r8, [pc, #0x34]         @ 0x18930 <wlxs_inner_rect+0x224>
   188f8:      	movw	r2, #0x2d6
   188fc:      	ldr	r11, [pc, #0x30]        @ 0x18934 <wlxs_inner_rect+0x228>
   18900:      	ldr	r10, [pc, #0x30]        @ 0x18938 <wlxs_inner_rect+0x22c>
   18904:      	add	r12, pc, r8
   18908:      	add	r0, pc, r11
   1890c:      	add	r3, r12, #512
   18910:      	add	r1, pc, r10
   18914:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xc254
   18918:      	andeq	r9, r0, r8, asr #1
   1891c:      	andeq	r8, r0, r0, ror r10
   18920:      	andeq	r9, r0, r12, asr #5
   18924:      	andeq	r9, r0, r4, lsr #1
   18928:      	andeq	r8, r0, r12, asr #22
   1892c:      	andeq	r9, r0, r8, lsr #5
   18930:      	andeq	r9, r0, r0, lsl #1
   18934:      	ldrdeq	r9, r10, [r0], -r4
   18938:      	andeq	r9, r0, r4, lsl #5
   1893c:      	mov	r0, #0
   18940:      	bx	lr
   18944:      	bx	lr
   18948:      	push	{r4, r5, lr}
   1894c:      	mov	r4, r0
   18950:      	ldr	r5, [r0, #0x34]
   18954:      	sub	sp, sp, #12
   18958:      	cmp	r5, #0
   1895c:      	beq	0x189a8 <wlxs_inner_rect+0x29c> @ imm = #0x44
   18960:      	ldr	r12, [r0, #0x44]
   18964:      	mov	r1, sp
   18968:      	ldr	r3, [r0, #0x48]
   1896c:      	add	r2, sp, #4
   18970:      	str	r12, [sp]
   18974:      	str	r3, [sp, #0x4]
   18978:      	bl	0x13278 <wlxs_load_image+0x910> @ imm = #-0x5708
   1897c:      	ldr	r1, [r5, #0x38]
   18980:      	mov	r0, r5
   18984:      	ldr	r12, [r4]
   18988:      	ldr	r2, [r4, #0x4]
   1898c:      	ldr	lr, [r5, #0x3c]
   18990:      	add	r4, r1, r12
   18994:      	ldm	sp, {r1, r3}
   18998:      	add	r5, lr, r2
   1899c:      	rsb	r1, r1, r4
   189a0:      	rsb	r2, r3, r5
   189a4:      	bl	0x1cebc <wlxs_view_move> @ imm = #0x4510
   189a8:      	add	sp, sp, #12
   189ac:      	pop	{r4, r5, pc}
   189b0:      	ldr	r12, [pc, #0x48]        @ 0x18a00 <wlxs_inner_rect+0x2f4>
   189b4:      	mov	r2, #1
   189b8:      	push	{r4, r5, r6, lr}
   189bc:      	add	r12, pc, r12
   189c0:      	ldr	lr, [pc, #0x3c]         @ 0x18a04 <wlxs_inner_rect+0x2f8>
   189c4:      	mov	r4, r1
   189c8:      	mov	r5, r0
   189cc:      	ldr	r1, [r12, lr]
   189d0:      	bl	0xc824 <wl_resource_create@plt> @ imm = #-0xc1b4
   189d4:      	cmp	r0, #0
   189d8:      	beq	0x189f4 <wlxs_inner_rect+0x2e8> @ imm = #0x14
   189dc:      	ldr	r1, [pc, #0x24]         @ 0x18a08 <wlxs_inner_rect+0x2fc>
   189e0:      	mov	r2, r4
   189e4:      	mov	r3, #0
   189e8:      	add	r1, pc, r1
   189ec:      	pop	{r4, r5, r6, lr}
   189f0:      	b	0xc74c <wl_resource_set_implementation@plt> @ imm = #-0xc2ac
   189f4:      	mov	r0, r5
   189f8:      	pop	{r4, r5, r6, lr}
   189fc:      	b	0xc4f4 <wl_client_post_no_memory@plt> @ imm = #-0xc510
   18a00:      	andeq	r3, r1, r8, rrx
   18a04:      	andeq	r0, r0, r0, ror #4
   18a08:      	strheq	r2, [r1], -r4
   18a0c:      	ldr	r1, [pc, #0x8]          @ 0x18a1c <wlxs_inner_rect+0x310>
   18a10:      	mov	r0, #1
   18a14:      	add	r1, pc, r1
   18a18:      	b	0x1e8a0 <wlxs_log>      @ imm = #0x5e80
   18a1c:      	andeq	r9, r0, r0, ror #5
   18a20:      	ldr	r1, [pc, #0x8]          @ 0x18a30 <wlxs_inner_rect+0x324>
   18a24:      	mov	r0, #1
   18a28:      	add	r1, pc, r1
   18a2c:      	b	0x1e8a0 <wlxs_log>      @ imm = #0x5e6c
   18a30:      	andeq	r9, r0, r8, ror #5
   18a34:      	ldr	r1, [pc, #0x8]          @ 0x18a44 <wlxs_inner_rect+0x338>
   18a38:      	mov	r0, #1
   18a3c:      	add	r1, pc, r1
   18a40:      	b	0x1e8a0 <wlxs_log>      @ imm = #0x5e58
   18a44:      	strdeq	r9, r10, [r0], -r0
   18a48:      	push	{r3, r4, r5, r6, r7, lr}
   18a4c:      	mov	r5, r0
   18a50:      	ldr	r4, [r0, #0x4]
   18a54:      	cmp	r4, #0
   18a58:      	beq	0x18ad4 <wlxs_inner_rect+0x3c8> @ imm = #0x74
   18a5c:      	mov	r0, r4
   18a60:      	bl	0x1a70c <wlxs_surface_get_primary_view> @ imm = #0x1ca4
   18a64:      	subs	r6, r0, #0
   18a68:      	beq	0x18a74 <wlxs_inner_rect+0x368> @ imm = #0x4
   18a6c:      	mov	r0, r6
   18a70:      	pop	{r3, r4, r5, r6, r7, pc}
   18a74:      	ldr	r7, [r5, #0x14]
   18a78:      	cmp	r7, #0
   18a7c:      	beq	0x18adc <wlxs_inner_rect+0x3d0> @ imm = #0x58
   18a80:      	mov	r0, r4
   18a84:      	bl	0x1c140 <wlxs_surface_add_view> @ imm = #0x36b4
   18a88:      	subs	r6, r0, #0
   18a8c:      	beq	0x18ac8 <wlxs_inner_rect+0x3bc> @ imm = #0x34
   18a90:      	ldr	r1, [r7, #0x4]
   18a94:      	ldr	r2, [r5, #0x18]
   18a98:      	cmp	r1, #0
   18a9c:      	ldr	r3, [r5, #0x1c]
   18aa0:      	beq	0x18ab4 <wlxs_inner_rect+0x3a8> @ imm = #0xc
   18aa4:      	ldr	r12, [r1]
   18aa8:      	mov	r1, r6
   18aac:      	ldr	r0, [r7]
   18ab0:      	blx	r12
   18ab4:      	ldr	r0, [r4, #0x4]
   18ab8:      	mov	r1, r6
   18abc:      	bl	0x10ce4 <wlxs_compositor_add_view> @ imm = #-0x7de0
   18ac0:      	mov	r0, r6
   18ac4:      	pop	{r3, r4, r5, r6, r7, pc}
   18ac8:      	ldr	r0, [r5]
   18acc:      	bl	0xc9a4 <wl_resource_post_no_memory@plt> @ imm = #-0xc130
   18ad0:      	b	0x18a6c <wlxs_inner_rect+0x360> @ imm = #-0x6c
   18ad4:      	mov	r6, r4
   18ad8:      	b	0x18a6c <wlxs_inner_rect+0x360> @ imm = #-0x74
   18adc:      	ldr	r3, [pc, #0x18]         @ 0x18afc <wlxs_inner_rect+0x3f0>
   18ae0:      	mov	r2, #166
   18ae4:      	ldr	r0, [pc, #0x14]         @ 0x18b00 <wlxs_inner_rect+0x3f4>
   18ae8:      	ldr	r4, [pc, #0x14]         @ 0x18b04 <wlxs_inner_rect+0x3f8>
   18aec:      	add	r1, pc, r3
   18af0:      	add	r0, pc, r0
   18af4:      	add	r3, pc, r4
   18af8:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xc438
   18afc:      	andeq	r9, r0, r0, ror #4
   18b00:      	andeq	r9, r0, r4, asr r2
   18b04:      	strdeq	r9, r10, [r0], -r0
   18b08:      	push	{r3, r4, r5, lr}
   18b0c:      	mov	r5, r1
   18b10:      	mov	r4, r2
   18b14:      	bl	0x18a48 <wlxs_inner_rect+0x33c> @ imm = #-0xd4
   18b18:      	cmp	r0, #0
   18b1c:      	popeq	{r3, r4, r5, pc}
   18b20:      	lsl	r1, r5, #8
   18b24:      	lsl	r2, r4, #8
   18b28:      	pop	{r3, r4, r5, lr}
   18b2c:      	b	0x1cebc <wlxs_view_move> @ imm = #0x4388
   18b30:      	push	{r4, r5, r6, lr}
   18b34:      	mov	r0, r1
   18b38:      	sub	sp, sp, #8
   18b3c:      	mov	r4, r2
   18b40:      	bl	0xc674 <wl_resource_get_user_data@plt> @ imm = #-0xc4d4
   18b44:      	mov	r5, r0
   18b48:      	ldr	r0, [r0, #0x4]
   18b4c:      	cmp	r0, #0
   18b50:      	beq	0x18bb4 <wlxs_inner_rect+0x4a8> @ imm = #0x5c
   18b54:      	ldr	r3, [r0, #0x4]
   18b58:      	cmp	r3, #0
   18b5c:      	beq	0x18be0 <wlxs_inner_rect+0x4d4> @ imm = #0x7c
   18b60:      	cmp	r4, #0
   18b64:      	beq	0x18bd4 <wlxs_inner_rect+0x4c8> @ imm = #0x68
   18b68:      	ldr	r4, [r4, #0x24]
   18b6c:      	cmp	r4, #0
   18b70:      	beq	0x18bbc <wlxs_inner_rect+0x4b0> @ imm = #0x44
   18b74:      	ldr	r1, [r4, #0x1c]
   18b78:      	mov	r0, r5
   18b7c:      	ldr	r2, [r4, #0x20]
   18b80:      	bl	0x18b08 <wlxs_inner_rect+0x3fc> @ imm = #-0x80
   18b84:      	mov	r0, r4
   18b88:      	ldr	r5, [r5]
   18b8c:      	bl	0x142d0 <wlxs_output_get_width> @ imm = #-0x48c4
   18b90:      	mov	r6, r0
   18b94:      	mov	r0, r4
   18b98:      	bl	0x14354 <wlxs_output_get_height> @ imm = #-0x484c
   18b9c:      	mov	r3, r6
   18ba0:      	mov	r1, #1
   18ba4:      	mov	r2, #10
   18ba8:      	str	r0, [sp]
   18bac:      	mov	r0, r5
   18bb0:      	bl	0xca40 <wl_resource_post_event@plt> @ imm = #-0xc178
   18bb4:      	add	sp, sp, #8
   18bb8:      	pop	{r4, r5, r6, pc}
   18bbc:      	ldr	r1, [pc, #0x40]         @ 0x18c04 <wlxs_inner_rect+0x4f8>
   18bc0:      	mov	r0, r4
   18bc4:      	add	r1, pc, r1
   18bc8:      	add	sp, sp, #8
   18bcc:      	pop	{r4, r5, r6, lr}
   18bd0:      	b	0x1e8a0 <wlxs_log>      @ imm = #0x5cc8
   18bd4:      	bl	0x1bb98 <wlxs_surface_post_frame+0x1c0> @ imm = #0x2fbc
   18bd8:      	mov	r4, r0
   18bdc:      	b	0x18b6c <wlxs_inner_rect+0x460> @ imm = #-0x78
   18be0:      	ldr	r0, [pc, #0x20]         @ 0x18c08 <wlxs_inner_rect+0x4fc>
   18be4:      	mov	r2, #304
   18be8:      	ldr	lr, [pc, #0x1c]         @ 0x18c0c <wlxs_inner_rect+0x500>
   18bec:      	ldr	r4, [pc, #0x1c]         @ 0x18c10 <wlxs_inner_rect+0x504>
   18bf0:      	add	r12, pc, r0
   18bf4:      	add	r3, r12, #32
   18bf8:      	add	r0, pc, lr
   18bfc:      	add	r1, pc, r4
   18c00:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xc540
   18c04:      	andeq	r9, r0, r4, lsr #3
   18c08:      	strdeq	r8, r9, [r0], -r4
   18c0c:      	andeq	r9, r0, r12, asr r1
   18c10:      	andeq	r9, r0, r0, asr r1
   18c14:      	push	{r4, r5, r6, lr}
   18c18:      	mov	r0, r1
   18c1c:      	ldr	r4, [sp, #0x10]
   18c20:      	bl	0xc674 <wl_resource_get_user_data@plt> @ imm = #-0xc5b4
   18c24:      	mov	r5, r0
   18c28:      	ldr	r0, [r0, #0x4]
   18c2c:      	cmp	r0, #0
   18c30:      	popeq	{r4, r5, r6, pc}
   18c34:      	ldr	r3, [r0, #0x4]
   18c38:      	cmp	r3, #0
   18c3c:      	beq	0x18cb8 <wlxs_inner_rect+0x5ac> @ imm = #0x74
   18c40:      	cmp	r4, #0
   18c44:      	beq	0x18cac <wlxs_inner_rect+0x5a0> @ imm = #0x60
   18c48:      	ldr	r4, [r4, #0x24]
   18c4c:      	cmp	r4, #0
   18c50:      	beq	0x18c98 <wlxs_inner_rect+0x58c> @ imm = #0x40
   18c54:      	ldr	r1, [r4, #0x1c]
   18c58:      	mov	r0, r5
   18c5c:      	ldr	r2, [r4, #0x20]
   18c60:      	bl	0x18b08 <wlxs_inner_rect+0x3fc> @ imm = #-0x160
   18c64:      	mov	r0, r4
   18c68:      	ldr	r5, [r5]
   18c6c:      	bl	0x142d0 <wlxs_output_get_width> @ imm = #-0x49a4
   18c70:      	mov	r6, r0
   18c74:      	mov	r0, r4
   18c78:      	bl	0x14354 <wlxs_output_get_height> @ imm = #-0x492c
   18c7c:      	mov	r3, r6
   18c80:      	mov	r1, #1
   18c84:      	mov	r2, #10
   18c88:      	str	r0, [sp, #0x10]
   18c8c:      	mov	r0, r5
   18c90:      	pop	{r4, r5, r6, lr}
   18c94:      	b	0xca40 <wl_resource_post_event@plt> @ imm = #-0xc25c
   18c98:      	ldr	r1, [pc, #0x3c]         @ 0x18cdc <wlxs_inner_rect+0x5d0>
   18c9c:      	mov	r0, r4
   18ca0:      	pop	{r4, r5, r6, lr}
   18ca4:      	add	r1, pc, r1
   18ca8:      	b	0x1e8a0 <wlxs_log>      @ imm = #0x5bf0
   18cac:      	bl	0x1bb98 <wlxs_surface_post_frame+0x1c0> @ imm = #0x2ee4
   18cb0:      	mov	r4, r0
   18cb4:      	b	0x18c4c <wlxs_inner_rect+0x540> @ imm = #-0x70
   18cb8:      	ldr	r0, [pc, #0x20]         @ 0x18ce0 <wlxs_inner_rect+0x5d4>
   18cbc:      	movw	r2, #0x10f
   18cc0:      	ldr	lr, [pc, #0x1c]         @ 0x18ce4 <wlxs_inner_rect+0x5d8>
   18cc4:      	ldr	r4, [pc, #0x1c]         @ 0x18ce8 <wlxs_inner_rect+0x5dc>
   18cc8:      	add	r12, pc, r0
   18ccc:      	add	r3, r12, #52
   18cd0:      	add	r0, pc, lr
   18cd4:      	add	r1, pc, r4
   18cd8:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xc618
   18cdc:      	strdeq	r9, r10, [r0], -r8
   18ce0:      	andeq	r8, r0, r12, lsl pc
   18ce4:      	andeq	r9, r0, r4, lsl #1
   18ce8:      	andeq	r9, r0, r8, ror r0
   18cec:      	push	{r3, r4, r5, r6, r7, r8, r9, r10, r11, lr}
   18cf0:      	mov	r0, r1
   18cf4:      	mov	r5, r2
   18cf8:      	mov	r7, r3
   18cfc:      	ldr	r6, [sp, #0x28]
   18d00:      	bl	0xc674 <wl_resource_get_user_data@plt> @ imm = #-0xc694
   18d04:      	mov	r4, r0
   18d08:      	mov	r0, r5
   18d0c:      	ldr	r5, [r4, #0x4]
   18d10:      	bl	0xc674 <wl_resource_get_user_data@plt> @ imm = #-0xc6a4
   18d14:      	cmp	r0, #0
   18d18:      	cmpne	r5, #0
   18d1c:      	popeq	{r3, r4, r5, r6, r7, r8, r9, r10, r11, pc}
   18d20:      	bl	0x1a70c <wlxs_surface_get_primary_view> @ imm = #0x19e4
   18d24:      	subs	r5, r0, #0
   18d28:      	beq	0x18df4 <wlxs_inner_rect+0x6e8> @ imm = #0xc4
   18d2c:      	ldr	r0, [r5, #0x34]
   18d30:      	cmp	r0, #0
   18d34:      	bne	0x18d6c <wlxs_inner_rect+0x660> @ imm = #0x30
   18d38:      	ldr	r8, [r5, #0x38]
   18d3c:      	mov	r0, r4
   18d40:      	ldr	r4, [r5, #0x3c]
   18d44:      	cmp	r8, #0
   18d48:      	add	r12, r8, #255
   18d4c:      	add	r9, r4, #255
   18d50:      	movlt	r8, r12
   18d54:      	cmp	r4, #0
   18d58:      	add	r1, r7, r8, asr #8
   18d5c:      	movlt	r4, r9
   18d60:      	add	r2, r6, r4, asr #8
   18d64:      	pop	{r3, r4, r5, r6, r7, r8, r9, r10, r11, lr}
   18d68:      	b	0x18b08 <wlxs_inner_rect+0x3fc> @ imm = #-0x268
   18d6c:      	mov	r0, r4
   18d70:      	bl	0x18a48 <wlxs_inner_rect+0x33c> @ imm = #-0x330
   18d74:      	subs	r8, r0, #0
   18d78:      	popeq	{r3, r4, r5, r6, r7, r8, r9, r10, r11, pc}
   18d7c:      	bl	0x1c4b4 <wlxs_view_get_src_width> @ imm = #0x3730
   18d80:      	lsl	r7, r7, #8
   18d84:      	lsl	r6, r6, #8
   18d88:      	add	r4, r8, #56
   18d8c:      	mov	r9, #0
   18d90:      	add	r10, r0, r7
   18d94:      	mov	r0, r8
   18d98:      	bl	0x1c4d4 <wlxs_view_get_src_height> @ imm = #0x3734
   18d9c:      	add	r11, r0, r6
   18da0:      	mov	r0, r8
   18da4:      	bl	0x1d1ec <wlxs_view_setup_transform> @ imm = #0x4440
   18da8:      	str	r11, [r8, #0x4c]
   18dac:      	str	r11, [r8, #0x54]
   18db0:      	str	r10, [r8, #0x40]
   18db4:      	str	r10, [r8, #0x50]
   18db8:      	str	r7, [r8, #0x38]
   18dbc:      	str	r6, [r8, #0x3c]
   18dc0:      	str	r6, [r8, #0x44]
   18dc4:      	str	r7, [r8, #0x48]
   18dc8:      	mov	r1, r4
   18dcc:      	add	r2, r4, #4
   18dd0:      	add	r9, r9, #1
   18dd4:      	mov	r0, r5
   18dd8:      	bl	0x1c9f4 <wlxs_view_transform_to_global> @ imm = #0x3c14
   18ddc:      	cmp	r9, #4
   18de0:      	add	r4, r4, #8
   18de4:      	bne	0x18dc8 <wlxs_inner_rect+0x6bc> @ imm = #-0x24
   18de8:      	mov	r0, r8
   18dec:      	pop	{r3, r4, r5, r6, r7, r8, r9, r10, r11, lr}
   18df0:      	b	0x1cd80 <wlxs_view_dirty_transform> @ imm = #0x3f88
   18df4:      	ldr	r2, [pc, #0x28]         @ 0x18e24 <wlxs_inner_rect+0x718>
   18df8:      	mov	r0, #1
   18dfc:      	ldr	r1, [pc, #0x24]         @ 0x18e28 <wlxs_inner_rect+0x71c>
   18e00:      	add	r3, pc, r2
   18e04:      	add	r2, r3, #84
   18e08:      	add	r1, pc, r1
   18e0c:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0x5a8c
   18e10:      	mov	r0, r4
   18e14:      	mov	r1, r5
   18e18:      	mov	r2, r5
   18e1c:      	pop	{r3, r4, r5, r6, r7, r8, r9, r10, r11, lr}
   18e20:      	b	0x18b08 <wlxs_inner_rect+0x3fc> @ imm = #-0x320
   18e24:      	andeq	r8, r0, r4, ror #27
   18e28:      	andeq	r8, r0, r8, asr #31
   18e2c:      	push	{r4, lr}
   18e30:      	subs	r4, r0, #0
   18e34:      	beq	0x18e50 <wlxs_inner_rect+0x744> @ imm = #0x14
   18e38:      	mov	r3, #0
   18e3c:      	str	r3, [r4, #-0x4]
   18e40:      	bl	0xc6d4 <wl_list_remove@plt> @ imm = #-0xc774
   18e44:      	mov	r0, r4
   18e48:      	pop	{r4, lr}
   18e4c:      	b	0xc590 <wl_list_init@plt> @ imm = #-0xc8c4
   18e50:      	ldr	r0, [pc, #0x10]         @ 0x18e68 <wlxs_inner_rect+0x75c>
   18e54:      	mov	r2, #376
   18e58:      	ldr	r1, [pc, #0xc]          @ 0x18e6c <wlxs_inner_rect+0x760>
   18e5c:      	add	r0, pc, r0
   18e60:      	add	r1, pc, r1
   18e64:      	bl	0x1ea54 <npe_abort>     @ imm = #0x5be8
   18e68:      	ldrdeq	r6, r7, [r0], -r8
   18e6c:      	andeq	r8, r0, r12, ror #29
   18e70:      	push	{r4, r5, r6, r7, r8, r9, lr}
   18e74:      	mov	r8, r0
   18e78:      	sub	sp, sp, #12
   18e7c:      	mov	r0, r3
   18e80:      	mov	r4, r3
   18e84:      	mov	r7, r1
   18e88:      	mov	r9, r2
   18e8c:      	bl	0xc674 <wl_resource_get_user_data@plt> @ imm = #-0xc820
   18e90:      	ldr	r6, [pc, #0xf0]         @ 0x18f88 <wlxs_inner_rect+0x87c>
   18e94:      	add	r6, pc, r6
   18e98:      	ldr	r12, [r0, #0x14]
   18e9c:      	mov	r5, r0
   18ea0:      	cmp	r12, #0
   18ea4:      	beq	0x18ee4 <wlxs_inner_rect+0x7d8> @ imm = #0x38
   18ea8:      	mov	r0, r4
   18eac:      	bl	0xc9c8 <wl_resource_get_id@plt> @ imm = #-0xc4ec
   18eb0:      	mov	r4, r0
   18eb4:      	ldr	r0, [r5, #0x14]
   18eb8:      	ldr	r0, [r0, #0x10]
   18ebc:      	bl	0xc9c8 <wl_resource_get_id@plt> @ imm = #-0xc4fc
   18ec0:      	ldr	r12, [pc, #0xc4]        @ 0x18f8c <wlxs_inner_rect+0x880>
   18ec4:      	mov	r3, r4
   18ec8:      	mov	r1, #0
   18ecc:      	add	r2, pc, r12
   18ed0:      	str	r0, [sp]
   18ed4:      	mov	r0, r7
   18ed8:      	bl	0xc5cc <wl_resource_post_error@plt> @ imm = #-0xc914
   18edc:      	add	sp, sp, #12
   18ee0:      	pop	{r4, r5, r6, r7, r8, r9, pc}
   18ee4:      	mov	r0, #1
   18ee8:      	mov	r1, #32
   18eec:      	bl	0xc62c <calloc@plt>     @ imm = #-0xc8c8
   18ef0:      	subs	r5, r0, #0
   18ef4:      	beq	0x18f70 <wlxs_inner_rect+0x864> @ imm = #0x74
   18ef8:      	ldr	r1, [pc, #0x90]         @ 0x18f90 <wlxs_inner_rect+0x884>
   18efc:      	mov	r3, r9
   18f00:      	mov	r0, r8
   18f04:      	mov	r2, #1
   18f08:      	ldr	r1, [r6, r1]
   18f0c:      	bl	0xc824 <wl_resource_create@plt> @ imm = #-0xc6f0
   18f10:      	subs	r9, r0, #0
   18f14:      	beq	0x18f70 <wlxs_inner_rect+0x864> @ imm = #0x54
   18f18:      	ldr	r2, [pc, #0x74]         @ 0x18f94 <wlxs_inner_rect+0x888>
   18f1c:      	ldr	r3, [pc, #0x74]         @ 0x18f98 <wlxs_inner_rect+0x88c>
   18f20:      	add	lr, pc, r2
   18f24:      	mov	r2, r5
   18f28:      	add	r1, lr, #4
   18f2c:      	add	r3, pc, r3
   18f30:      	bl	0xc74c <wl_resource_set_implementation@plt> @ imm = #-0xc7ec
   18f34:      	mov	r0, r7
   18f38:      	bl	0xc674 <wl_resource_get_user_data@plt> @ imm = #-0xc8cc
   18f3c:      	ldr	r8, [pc, #0x58]         @ 0x18f9c <wlxs_inner_rect+0x890>
   18f40:      	add	r7, pc, r8
   18f44:      	str	r0, [r5, #0x14]
   18f48:      	mov	r0, r4
   18f4c:      	bl	0xc674 <wl_resource_get_user_data@plt> @ imm = #-0xc8e0
   18f50:      	mov	r1, r5
   18f54:      	str	r7, [r5, #0x10]
   18f58:      	str	r0, [r5, #0x4]
   18f5c:      	mov	r0, r4
   18f60:      	str	r9, [r1], #8
   18f64:      	add	sp, sp, #12
   18f68:      	pop	{r4, r5, r6, r7, r8, r9, lr}
   18f6c:      	b	0xc800 <wl_resource_add_destroy_listener@plt> @ imm = #-0xc774
   18f70:      	mov	r0, r8
   18f74:      	bl	0xc4f4 <wl_client_post_no_memory@plt> @ imm = #-0xca88
   18f78:      	mov	r0, r5
   18f7c:      	add	sp, sp, #12
   18f80:      	pop	{r4, r5, r6, r7, r8, r9, lr}
   18f84:      	b	0xc728 <free@plt>       @ imm = #-0xc864
   18f88:      	muleq	r1, r0, r11
   18f8c:      	andeq	r8, r0, r4, lsr #30
   18f90:      	andeq	r0, r0, r12, ror r2
   18f94:      	andeq	r2, r1, r12, ror r9
   18f98:      	andeq	r0, r0, r12, rrx
   18f9c:      	<unknown>
   18fa0:      	push	{r4, lr}
   18fa4:      	bl	0xc674 <wl_resource_get_user_data@plt> @ imm = #-0xc938
   18fa8:      	subs	r4, r0, #0
   18fac:      	beq	0x18fd4 <wlxs_inner_rect+0x8c8> @ imm = #0x20
   18fb0:      	add	r0, r4, #8
   18fb4:      	bl	0xc6d4 <wl_list_remove@plt> @ imm = #-0xc8e8
   18fb8:      	ldr	r0, [r4, #0x18]
   18fbc:      	bl	0xc728 <free@plt>       @ imm = #-0xc89c
   18fc0:      	ldr	r0, [r4, #0x1c]
   18fc4:      	bl	0xc728 <free@plt>       @ imm = #-0xc8a4
   18fc8:      	mov	r0, r4
   18fcc:      	pop	{r4, lr}
   18fd0:      	b	0xc728 <free@plt>       @ imm = #-0xc8b0
   18fd4:      	ldr	r3, [pc, #0x1c]         @ 0x18ff8 <wlxs_inner_rect+0x8ec>
   18fd8:      	movw	r2, #0x16d
   18fdc:      	ldr	r0, [pc, #0x18]         @ 0x18ffc <wlxs_inner_rect+0x8f0>
   18fe0:      	ldr	r12, [pc, #0x18]        @ 0x19000 <wlxs_inner_rect+0x8f4>
   18fe4:      	add	r1, pc, r3
   18fe8:      	add	r3, r1, #112
   18fec:      	add	r0, pc, r0
   18ff0:      	add	r1, pc, r12
   18ff4:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xc934
   18ff8:      	andeq	r8, r0, r0, lsl #24
   18ffc:      	andeq	r8, r0, r8, lsr #28
   19000:      	andeq	r8, r0, r12, asr sp
   19004:      	push	{r3, r4, r5, lr}
   19008:      	bl	0xc674 <wl_resource_get_user_data@plt> @ imm = #-0xc99c
   1900c:      	mov	r4, r0
   19010:      	ldr	r0, [r0, #0x4]
   19014:      	cmp	r0, #0
   19018:      	popeq	{r3, r4, r5, pc}
   1901c:      	bl	0x1a70c <wlxs_surface_get_primary_view> @ imm = #0x16e8
   19020:      	subs	r1, r0, #0
   19024:      	popeq	{r3, r4, r5, pc}
   19028:      	ldr	r12, [r4, #0x14]
   1902c:      	cmp	r12, #0
   19030:      	beq	0x19058 <wlxs_inner_rect+0x94c> @ imm = #0x20
   19034:      	ldr	r5, [r12, #0x4]
   19038:      	ldr	r2, [r4, #0x18]
   1903c:      	cmp	r5, #0
   19040:      	ldr	r3, [r4, #0x1c]
   19044:      	popeq	{r3, r4, r5, pc}
   19048:      	ldr	r4, [r5]
   1904c:      	ldr	r0, [r12]
   19050:      	blx	r4
   19054:      	pop	{r3, r4, r5, pc}
   19058:      	ldr	r3, [pc, #0x1c]         @ 0x1907c <wlxs_inner_rect+0x970>
   1905c:      	mov	r2, #140
   19060:      	ldr	r0, [pc, #0x18]         @ 0x19080 <wlxs_inner_rect+0x974>
   19064:      	ldr	r4, [pc, #0x18]         @ 0x19084 <wlxs_inner_rect+0x978>
   19068:      	add	r1, pc, r3
   1906c:      	add	r3, r1, #136
   19070:      	add	r0, pc, r0
   19074:      	add	r1, pc, r4
   19078:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xc9b8
   1907c:      	andeq	r8, r0, r12, ror r11
   19080:      	ldrdeq	r8, r9, [r0], -r4
   19084:      	ldrdeq	r8, r9, [r0], -r8
   19088:      	push	{r4, r5, r6, lr}
   1908c:      	mov	r0, r1
   19090:      	mov	r6, r2
   19094:      	mov	r5, r1
   19098:      	bl	0xc674 <wl_resource_get_user_data@plt> @ imm = #-0xca2c
   1909c:      	mov	r4, r0
   190a0:      	ldr	r0, [r0, #0x18]
   190a4:      	bl	0xc728 <free@plt>       @ imm = #-0xc984
   190a8:      	mov	r0, r6
   190ac:      	bl	0xcad0 <__strdup@plt>   @ imm = #-0xc5e4
   190b0:      	ldr	r3, [r4, #0x1c]
   190b4:      	cmp	r3, #0
   190b8:      	str	r0, [r4, #0x18]
   190bc:      	popeq	{r4, r5, r6, pc}
   190c0:      	mov	r0, r5
   190c4:      	pop	{r4, r5, r6, lr}
   190c8:      	b	0x19004 <wlxs_inner_rect+0x8f8> @ imm = #-0xcc
   190cc:      	push	{r4, r5, r6, lr}
   190d0:      	mov	r0, r1
   190d4:      	mov	r4, r1
   190d8:      	mov	r6, r2
   190dc:      	bl	0xc674 <wl_resource_get_user_data@plt> @ imm = #-0xca70
   190e0:      	mov	r5, r0
   190e4:      	ldr	r0, [r0, #0x1c]
   190e8:      	bl	0xc728 <free@plt>       @ imm = #-0xc9c8
   190ec:      	mov	r0, r6
   190f0:      	bl	0xcad0 <__strdup@plt>   @ imm = #-0xc628
   190f4:      	str	r0, [r5, #0x1c]
   190f8:      	mov	r0, r4
   190fc:      	pop	{r4, r5, r6, lr}
   19100:      	b	0x19004 <wlxs_inner_rect+0x8f8> @ imm = #-0x104
   19104:      	push	{r3, lr}
   19108:      	mov	r0, r1
   1910c:      	bl	0xc674 <wl_resource_get_user_data@plt> @ imm = #-0xcaa0
   19110:      	subs	r3, r0, #0
   19114:      	beq	0x19134 <wlxs_inner_rect+0xa28> @ imm = #0x18
   19118:      	ldr	r1, [r3, #0x4]
   1911c:      	cmp	r1, #0
   19120:      	popeq	{r3, pc}
   19124:      	mov	r1, #0
   19128:      	mov	r2, r1
   1912c:      	pop	{r3, lr}
   19130:      	b	0x18b08 <wlxs_inner_rect+0x3fc> @ imm = #-0x630
   19134:      	ldr	r0, [pc, #0x1c]         @ 0x19158 <wlxs_inner_rect+0xa4c>
   19138:      	mov	r2, #199
   1913c:      	ldr	lr, [pc, #0x18]         @ 0x1915c <wlxs_inner_rect+0xa50>
   19140:      	ldr	r1, [pc, #0x18]         @ 0x19160 <wlxs_inner_rect+0xa54>
   19144:      	add	r12, pc, r0
   19148:      	add	r3, r12, #172
   1914c:      	add	r0, pc, lr
   19150:      	add	r1, pc, r1
   19154:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xca94
   19158:      	andeq	r8, r0, r0, lsr #21
   1915c:      	andeq	r8, r0, r8, asr #25
   19160:      	strdeq	r8, r9, [r0], -r12
   19164:      	cmp	r0, #0
   19168:      	push	{r3, lr}
   1916c:      	beq	0x19184 <wlxs_inner_rect+0xa78> @ imm = #0x10
   19170:      	ldr	r1, [pc, #0x30]         @ 0x191a8 <wlxs_inner_rect+0xa9c>
   19174:      	mov	r2, #0
   19178:      	pop	{r3, lr}
   1917c:      	add	r1, pc, r1
   19180:      	b	0x1311c <wlxs_load_image+0x7b4> @ imm = #-0x606c
   19184:      	ldr	r3, [pc, #0x20]         @ 0x191ac <wlxs_inner_rect+0xaa0>
   19188:      	mov	r2, #97
   1918c:      	ldr	r0, [pc, #0x1c]         @ 0x191b0 <wlxs_inner_rect+0xaa4>
   19190:      	ldr	lr, [pc, #0x1c]         @ 0x191b4 <wlxs_inner_rect+0xaa8>
   19194:      	add	r12, pc, r3
   19198:      	add	r0, pc, r0
   1919c:      	add	r3, r12, #200
   191a0:      	add	r1, pc, lr
   191a4:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xcae4
   191a8:      	andeq	r2, r1, r4, lsr #25
   191ac:      	andeq	r8, r0, r0, asr r10
   191b0:      	andeq	r8, r0, r4, lsl #25
   191b4:      	andeq	r8, r0, r12, lsr #23
   191b8:      	push	{r4, r5, r6, lr}
   191bc:      	mov	r0, r1
   191c0:      	mov	r4, r2
   191c4:      	mov	r5, r3
   191c8:      	bl	0xc674 <wl_resource_get_user_data@plt> @ imm = #-0xcb5c
   191cc:      	mov	r1, r5
   191d0:      	mov	r6, r0
   191d4:      	ldr	r0, [r4, #0x24]
   191d8:      	bl	0x13500 <wlxs_load_image+0xb98> @ imm = #-0x5ce0
   191dc:      	subs	r2, r0, #0
   191e0:      	popeq	{r4, r5, r6, pc}
   191e4:      	ldr	r3, [r6, #0x4]
   191e8:      	cmp	r3, #0
   191ec:      	popeq	{r4, r5, r6, pc}
   191f0:      	ldr	r1, [r2, #0x24]
   191f4:      	ldr	r12, [r3]
   191f8:      	cmp	r1, r12
   191fc:      	popne	{r4, r5, r6, pc}
   19200:      	pop	{r4, r5, r6, lr}
   19204:      	b	0x19164 <wlxs_inner_rect+0xa58> @ imm = #-0xa8
   19208:      	ldr	r12, [r0, #0x4]
   1920c:      	push	{r3, lr}
   19210:      	cmp	r12, #0
   19214:      	popeq	{r3, pc}
   19218:      	ldr	r12, [r12]
   1921c:      	ldr	r0, [r0]
   19220:      	blx	r12
   19224:      	pop	{r3, pc}

00019228 <wlxs_surface_post_resize>:
   19228:      	ldr	r0, [r0]
   1922c:      	push	{r4, r5, lr}
   19230:      	cmp	r0, #0
   19234:      	sub	sp, sp, #12
   19238:      	mov	r5, r1
   1923c:      	mov	r4, r2
   19240:      	beq	0x19278 <wlxs_surface_post_resize+0x50> @ imm = #0x30
   19244:      	ldr	r1, [pc, #0x50]         @ 0x1929c <wlxs_surface_post_resize+0x74>
   19248:      	add	r1, pc, r1
   1924c:      	bl	0xc5c0 <wl_resource_get_destroy_listener@plt> @ imm = #-0xcc94
   19250:      	cmp	r0, #0
   19254:      	beq	0x19270 <wlxs_surface_post_resize+0x48> @ imm = #0x14
   19258:      	ldr	r0, [r0, #-0x8]
   1925c:      	mov	r3, r5
   19260:      	str	r4, [sp]
   19264:      	mov	r1, #1
   19268:      	mov	r2, #0
   1926c:      	bl	0xca40 <wl_resource_post_event@plt> @ imm = #-0xc834
   19270:      	add	sp, sp, #12
   19274:      	pop	{r4, r5, pc}
   19278:      	ldr	r3, [pc, #0x20]         @ 0x192a0 <wlxs_surface_post_resize+0x78>
   1927c:      	mov	r2, #424
   19280:      	ldr	r0, [pc, #0x1c]         @ 0x192a4 <wlxs_surface_post_resize+0x7c>
   19284:      	ldr	lr, [pc, #0x1c]         @ 0x192a8 <wlxs_surface_post_resize+0x80>
   19288:      	add	r12, pc, r3
   1928c:      	add	r0, pc, r0
   19290:      	add	r3, r12, #216
   19294:      	add	r1, pc, lr
   19298:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xcbd8
   1929c:      	<unknown>
   192a0:      	andeq	r8, r0, r12, asr r9
   192a4:      	muleq	r0, r8, r11
   192a8:      	strheq	r8, [r0], -r8

000192ac <wlxs_shell_install_plugin>:
   192ac:      	cmp	r0, #0
   192b0:      	push	{r3, lr}
   192b4:      	beq	0x192c0 <wlxs_shell_install_plugin+0x14> @ imm = #0x4
   192b8:      	stm	r0, {r1, r2}
   192bc:      	pop	{r3, pc}
   192c0:      	ldr	r3, [pc, #0x1c]         @ 0x192e4 <wlxs_shell_install_plugin+0x38>
   192c4:      	movw	r2, #0x1c3
   192c8:      	ldr	r0, [pc, #0x18]         @ 0x192e8 <wlxs_shell_install_plugin+0x3c>
   192cc:      	ldr	r12, [pc, #0x18]        @ 0x192ec <wlxs_shell_install_plugin+0x40>
   192d0:      	add	r1, pc, r3
   192d4:      	add	r3, r1, #244
   192d8:      	add	r0, pc, r0
   192dc:      	add	r1, pc, r12
   192e0:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xcc20
   192e4:      	andeq	r8, r0, r4, lsl r9
   192e8:      	andeq	r8, r0, r12, ror #20
   192ec:      	andeq	r8, r0, r0, ror r10
   192f0:      	ldr	r2, [pc, #0x5c]         @ 0x19354 <wlxs_shell_install_plugin+0xa8>
   192f4:      	mov	r1, #8
   192f8:      	push	{r4, r5, r6, lr}
   192fc:      	add	r2, pc, r2
   19300:      	sub	sp, sp, #8
   19304:      	mov	r6, r0
   19308:      	movw	r3, #0x1cb
   1930c:      	mov	r0, #1
   19310:      	bl	0x1eb6c <wcalloc_real>  @ imm = #0x5854
   19314:      	ldr	r5, [pc, #0x3c]         @ 0x19358 <wlxs_shell_install_plugin+0xac>
   19318:      	ldr	lr, [pc, #0x3c]         @ 0x1935c <wlxs_shell_install_plugin+0xb0>
   1931c:      	mov	r2, #1
   19320:      	add	r5, pc, r5
   19324:      	ldr	r12, [pc, #0x34]        @ 0x19360 <wlxs_shell_install_plugin+0xb4>
   19328:      	mov	r1, r5
   1932c:      	ldr	r1, [r5, lr]
   19330:      	mov	r4, r0
   19334:      	mov	r0, r6
   19338:      	mov	r3, r4
   1933c:      	add	r6, pc, r12
   19340:      	str	r6, [sp]
   19344:      	bl	0xc89c <wl_global_create@plt> @ imm = #-0xcab0
   19348:      	mov	r0, r4
   1934c:      	add	sp, sp, #8
   19350:      	pop	{r4, r5, r6, pc}
   19354:      	andeq	r8, r0, r0, asr r10
   19358:      	andeq	r2, r1, r4, lsl #14
   1935c:      	andeq	r0, r0, r0, ror #4
   19360:      	<unknown>
   19364:      	b	0xc728 <free@plt>       @ imm = #-0xcc44
   19368:      	push	{r4, lr}
   1936c:      	ldr	r4, [pc, #0x24]         @ 0x19398 <wlxs_shell_install_plugin+0xec>
   19370:      	ldr	r3, [pc, #0x24]         @ 0x1939c <wlxs_shell_install_plugin+0xf0>
   19374:      	add	r4, pc, r4
   19378:      	ldr	r0, [r4, r3]
   1937c:      	ldr	r0, [r0]
   19380:      	bl	0xc794 <fflush@plt>     @ imm = #-0xcbf4
   19384:      	ldr	r1, [pc, #0x14]         @ 0x193a0 <wlxs_shell_install_plugin+0xf4>
   19388:      	ldr	r2, [r4, r1]
   1938c:      	pop	{r4, lr}
   19390:      	ldr	r0, [r2]
   19394:      	b	0xc794 <fflush@plt>     @ imm = #-0xcc08
   19398:      	strheq	r2, [r1], -r0
   1939c:      	andeq	r0, r0, r0, lsl #5
   193a0:      	andeq	r0, r0, r8, ror r2
   193a4:      	ldr	r12, [pc, #0x84]        @ 0x19430 <wlxs_shell_install_plugin+0x184>
   193a8:      	push	{r4, lr}
   193ac:      	add	r12, pc, r12
   193b0:      	cmp	r0, r12
   193b4:      	ldr	r12, [pc, #0x78]        @ 0x19434 <wlxs_shell_install_plugin+0x188>
   193b8:      	add	r12, pc, r12
   193bc:      	bne	0x19410 <wlxs_shell_install_plugin+0x164> @ imm = #0x4c
   193c0:      	ldr	r0, [r0, #0x8]
   193c4:      	cmp	r0, r1
   193c8:      	poplo	{r4, pc}
   193cc:      	cmp	r1, #1
   193d0:      	bls	0x19400 <wlxs_shell_install_plugin+0x154> @ imm = #0x28
   193d4:      	ldr	lr, [pc, #0x5c]         @ 0x19438 <wlxs_shell_install_plugin+0x18c>
   193d8:      	ldr	r12, [r12, lr]
   193dc:      	ldr	r4, [r12]
   193e0:      	mov	r1, r2
   193e4:      	mov	r0, r4
   193e8:      	mov	r2, r3
   193ec:      	bl	0xca64 <vfprintf@plt>   @ imm = #-0xc990
   193f0:      	mov	r1, r4
   193f4:      	mov	r0, #10
   193f8:      	pop	{r4, lr}
   193fc:      	b	0xc944 <fputc@plt>      @ imm = #-0xcac0
   19400:      	ldr	r1, [pc, #0x34]         @ 0x1943c <wlxs_shell_install_plugin+0x190>
   19404:      	ldr	r4, [r12, r1]
   19408:      	ldr	r4, [r4]
   1940c:      	b	0x193e0 <wlxs_shell_install_plugin+0x134> @ imm = #-0x34
   19410:      	ldr	r2, [pc, #0x28]         @ 0x19440 <wlxs_shell_install_plugin+0x194>
   19414:      	ldr	r3, [pc, #0x28]         @ 0x19444 <wlxs_shell_install_plugin+0x198>
   19418:      	ldr	r4, [pc, #0x28]         @ 0x19448 <wlxs_shell_install_plugin+0x19c>
   1941c:      	add	r0, pc, r2
   19420:      	add	r1, pc, r3
   19424:      	mov	r2, #50
   19428:      	add	r3, pc, r4
   1942c:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xcd6c
   19430:      	andeq	r2, r1, r0, lsl #21
   19434:      	andeq	r2, r1, r12, ror #12
   19438:      	andeq	r0, r0, r8, ror r2
   1943c:      	andeq	r0, r0, r0, lsl #5
   19440:      	andeq	r8, r0, r12, lsr #20
   19444:      	andeq	r8, r0, r4, asr #20
   19448:      	andeq	r8, r0, r0, lsl r10
   1944c:      	ldr	r0, [pc, #0x4]          @ 0x19458 <wlxs_shell_install_plugin+0x1ac>
   19450:      	add	r0, pc, r0
   19454:      	bx	lr
   19458:      	ldrdeq	r2, r3, [r1], -r12
   1945c:      	ldr	r3, [pc, #0x8]          @ 0x1946c <wlxs_shell_install_plugin+0x1c0>
   19460:      	add	r1, pc, r3
   19464:      	str	r0, [r1, #0x8]
   19468:      	bx	lr
   1946c:      	andeq	r2, r1, r12, asr #19
   19470:      	push	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
   19474:      	subs	r10, r1, #0
   19478:      	sub	sp, sp, #68
   1947c:      	mov	r8, r0
   19480:      	bne	0x19490 <wlxs_shell_install_plugin+0x1e4> @ imm = #0x8
   19484:      	ldrb	r3, [r0, #0xec]
   19488:      	cmp	r3, #0
   1948c:      	beq	0x1961c <wlxs_shell_install_plugin+0x370> @ imm = #0x188
   19490:      	ldr	r0, [r8, #0x1c]
   19494:      	cmp	r0, #0
   19498:      	beq	0x196a8 <wlxs_shell_install_plugin+0x3fc> @ imm = #0x208
   1949c:      	add	r6, sp, #32
   194a0:      	add	r5, sp, #48
   194a4:      	mov	r9, #0
   194a8:      	str	r8, [sp, #0x1c]
   194ac:      	str	r9, [sp, #0x8]
   194b0:      	str	r9, [sp, #0x14]
   194b4:      	str	r9, [sp, #0x10]
   194b8:      	ldr	r12, [sp, #0x1c]
   194bc:      	sub	r2, r0, #4
   194c0:      	str	r2, [sp, #0xc]
   194c4:      	add	r1, r12, #24
   194c8:      	str	r1, [sp, #0x18]
   194cc:      	ldr	r4, [sp, #0x18]
   194d0:      	cmp	r4, r0
   194d4:      	bne	0x19500 <wlxs_shell_install_plugin+0x254> @ imm = #0x24
   194d8:      	b	0x19668 <wlxs_shell_install_plugin+0x3bc> @ imm = #0x188
   194dc:      	ldr	r3, [sp, #0xc]
   194e0:      	ldr	r1, [r3, #0x8]
   194e4:      	cmp	r1, #0
   194e8:      	beq	0x196c0 <wlxs_shell_install_plugin+0x414> @ imm = #0x1d0
   194ec:      	ldr	r12, [sp, #0x18]
   194f0:      	sub	r0, r1, #4
   194f4:      	str	r0, [sp, #0xc]
   194f8:      	cmp	r12, r1
   194fc:      	beq	0x19668 <wlxs_shell_install_plugin+0x3bc> @ imm = #0x164
   19500:      	ldr	r11, [sp, #0x10]
   19504:      	mov	r1, r6
   19508:      	ldr	r3, [sp, #0x14]
   1950c:      	ldr	r7, [r8, #0x20]
   19510:      	ldr	r10, [r8, #0x24]
   19514:      	ldr	r0, [sp, #0xc]
   19518:      	add	lr, r11, r7
   1951c:      	add	r12, r3, r10
   19520:      	str	r11, [sp, #0x20]
   19524:      	str	r3, [sp, #0x24]
   19528:      	str	lr, [sp, #0x28]
   1952c:      	str	r12, [sp, #0x2c]
   19530:      	bl	0x1c1f0 <wlxs_surface_add_view+0xb0> @ imm = #0x2cb8
   19534:      	cmp	r0, #0
   19538:      	beq	0x194dc <wlxs_shell_install_plugin+0x230> @ imm = #-0x64
   1953c:      	ldr	r0, [sp, #0xc]
   19540:      	mov	r1, r6
   19544:      	bl	0x1ca8c <wlxs_view_get_transformed_bounding_rect> @ imm = #0x3540
   19548:      	ldr	r2, [r8, #0x4]
   1954c:      	ldr	r4, [r2, #0x14]
   19550:      	cmp	r4, #0
   19554:      	bne	0x19560 <wlxs_shell_install_plugin+0x2b4> @ imm = #0x4
   19558:      	b	0x197f4 <wlxs_shell_install_plugin+0x548> @ imm = #0x294
   1955c:      	ldr	r2, [r8, #0x4]
   19560:      	add	r0, r2, #16
   19564:      	cmp	r4, r0
   19568:      	beq	0x194dc <wlxs_shell_install_plugin+0x230> @ imm = #-0x94
   1956c:      	ldm	r6, {r0, r1, r2, r3}
   19570:      	ldr	r11, [r4, #0x1c]
   19574:      	ldr	r10, [r4, #0x20]
   19578:      	stm	r5, {r0, r1, r2, r3}
   1957c:      	mov	r0, r4
   19580:      	bl	0x142d0 <wlxs_output_get_width> @ imm = #-0x52b8
   19584:      	mov	r7, r0
   19588:      	mov	r0, r4
   1958c:      	bl	0x14354 <wlxs_output_get_height> @ imm = #-0x5240
   19590:      	mov	r1, r11
   19594:      	mov	r2, r10
   19598:      	mov	r3, r7
   1959c:      	str	r0, [sp]
   195a0:      	mov	r0, r5
   195a4:      	bl	0x1721c <wlxs_rect_intersect> @ imm = #-0x2390
   195a8:      	cmp	r0, #0
   195ac:      	beq	0x195e8 <wlxs_shell_install_plugin+0x33c> @ imm = #0x34
   195b0:      	ldr	lr, [sp, #0x38]
   195b4:      	ldr	r2, [sp, #0x30]
   195b8:      	ldr	r3, [sp, #0x3c]
   195bc:      	ldr	r1, [sp, #0x34]
   195c0:      	rsb	r12, r2, lr
   195c4:      	ldr	r7, [r4, #0x28]
   195c8:      	mov	lr, #1
   195cc:      	rsb	r0, r1, r3
   195d0:      	ldr	r10, [sp, #0x8]
   195d4:      	orr	r9, r9, lr, lsl r7
   195d8:      	mul	r11, r0, r12
   195dc:      	cmp	r11, r10
   195e0:      	strgt	r7, [r8, #0xe8]
   195e4:      	strgt	r11, [sp, #0x8]
   195e8:      	ldr	r4, [r4, #0x4]
   195ec:      	cmp	r4, #0
   195f0:      	bne	0x1955c <wlxs_shell_install_plugin+0x2b0> @ imm = #-0x9c
   195f4:      	ldr	r8, [pc, #0x210]        @ 0x1980c <wlxs_shell_install_plugin+0x560>
   195f8:      	movw	r2, #0x1a7
   195fc:      	ldr	r9, [pc, #0x20c]        @ 0x19810 <wlxs_shell_install_plugin+0x564>
   19600:      	add	r0, pc, r8
   19604:      	add	r1, pc, r9
   19608:      	bl	0x1ea54 <npe_abort>     @ imm = #0x5444
   1960c:      	str	r9, [r8, #0xe4]
   19610:      	mov	r10, #1
   19614:      	mov	r9, #0
   19618:      	strb	r9, [r8, #0xec]
   1961c:      	ldr	r0, [r8, #0x8]
   19620:      	lsrs	r2, r0, #2
   19624:      	beq	0x19660 <wlxs_shell_install_plugin+0x3b4> @ imm = #0x34
   19628:      	mov	r4, #0
   1962c:      	mov	r7, r4
   19630:      	ldr	r12, [r8, #0x10]
   19634:      	ldr	r11, [r12, r4, lsl #2]
   19638:      	cmp	r11, #0
   1963c:      	beq	0x19650 <wlxs_shell_install_plugin+0x3a4> @ imm = #0xc
   19640:      	ldr	r0, [r11, #0xc]
   19644:      	mov	r1, r10
   19648:      	bl	0x19470 <wlxs_shell_install_plugin+0x1c4> @ imm = #-0x1e0
   1964c:      	ldr	r0, [r8, #0x8]
   19650:      	add	r7, r7, #1
   19654:      	cmp	r7, r0, lsr #2
   19658:      	mov	r4, r7
   1965c:      	blo	0x19630 <wlxs_shell_install_plugin+0x384> @ imm = #-0x34
   19660:      	add	sp, sp, #68
   19664:      	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}
   19668:      	ldr	r11, [sp, #0x1c]
   1966c:      	ldr	r10, [r11, #0x14]
   19670:      	cmp	r10, #0
   19674:      	beq	0x196d8 <wlxs_shell_install_plugin+0x42c> @ imm = #0x5c
   19678:      	ldr	r7, [r10, #0x8]
   1967c:      	ldm	r10, {r1, r2}
   19680:      	ldr	r4, [sp, #0x10]
   19684:      	ldr	r0, [r7, #0x1c]
   19688:      	add	r3, r4, r1
   1968c:      	ldr	r1, [sp, #0x14]
   19690:      	cmp	r0, #0
   19694:      	str	r7, [sp, #0x1c]
   19698:      	add	r2, r1, r2
   1969c:      	str	r3, [sp, #0x10]
   196a0:      	str	r2, [sp, #0x14]
   196a4:      	bne	0x194b8 <wlxs_shell_install_plugin+0x20c> @ imm = #-0x1f4
   196a8:      	ldr	r5, [pc, #0x164]        @ 0x19814 <wlxs_shell_install_plugin+0x568>
   196ac:      	movw	r2, #0x19d
   196b0:      	ldr	r11, [pc, #0x160]       @ 0x19818 <wlxs_shell_install_plugin+0x56c>
   196b4:      	add	r0, pc, r5
   196b8:      	add	r1, pc, r11
   196bc:      	bl	0x1ea54 <npe_abort>     @ imm = #0x5390
   196c0:      	ldr	r2, [pc, #0x154]        @ 0x1981c <wlxs_shell_install_plugin+0x570>
   196c4:      	ldr	r10, [pc, #0x154]       @ 0x19820 <wlxs_shell_install_plugin+0x574>
   196c8:      	add	r0, pc, r2
   196cc:      	movw	r2, #0x19d
   196d0:      	add	r1, pc, r10
   196d4:      	bl	0x1ea54 <npe_abort>     @ imm = #0x5378
   196d8:      	ldr	r6, [r8, #0xe4]
   196dc:      	cmp	r6, r9
   196e0:      	beq	0x19610 <wlxs_shell_install_plugin+0x364> @ imm = #-0xd8
   196e4:      	ldr	r12, [r8, #0x4]
   196e8:      	ldr	r6, [r12, #0x14]
   196ec:      	cmp	r6, #0
   196f0:      	bne	0x19708 <wlxs_shell_install_plugin+0x45c> @ imm = #0x10
   196f4:      	b	0x197dc <wlxs_shell_install_plugin+0x530> @ imm = #0xe0
   196f8:      	ldr	r6, [r6, #0x4]
   196fc:      	cmp	r6, #0
   19700:      	beq	0x197ac <wlxs_shell_install_plugin+0x500> @ imm = #0xa4
   19704:      	ldr	r12, [r8, #0x4]
   19708:      	add	r5, r12, #16
   1970c:      	cmp	r6, r5
   19710:      	beq	0x1960c <wlxs_shell_install_plugin+0x360> @ imm = #-0x10c
   19714:      	ldr	r0, [r8]
   19718:      	mov	r1, #1
   1971c:      	ldr	r3, [r6, #0x28]
   19720:      	cmp	r0, #0
   19724:      	lsl	r11, r1, r3
   19728:      	beq	0x196f8 <wlxs_shell_install_plugin+0x44c> @ imm = #-0x38
   1972c:      	ldr	r2, [r8, #0xe4]
   19730:      	eor	r5, r9, r2
   19734:      	tst	r5, r11
   19738:      	beq	0x196f8 <wlxs_shell_install_plugin+0x44c> @ imm = #-0x48
   1973c:      	bl	0xc4d0 <wl_resource_get_client@plt> @ imm = #-0xd274
   19740:      	ldr	r4, [r6, #0xc]
   19744:      	cmp	r4, #0
   19748:      	mov	r10, r0
   1974c:      	beq	0x197c4 <wlxs_shell_install_plugin+0x518> @ imm = #0x70
   19750:      	add	r5, r6, #8
   19754:      	cmp	r4, r5
   19758:      	beq	0x196f8 <wlxs_shell_install_plugin+0x44c> @ imm = #-0x68
   1975c:      	and	r11, r9, r11
   19760:      	b	0x19778 <wlxs_shell_install_plugin+0x4cc> @ imm = #0x10
   19764:      	ldr	r4, [r4, #0x4]
   19768:      	cmp	r4, #0
   1976c:      	beq	0x197c4 <wlxs_shell_install_plugin+0x518> @ imm = #0x50
   19770:      	cmp	r4, r5
   19774:      	beq	0x196f8 <wlxs_shell_install_plugin+0x44c> @ imm = #-0x84
   19778:      	mov	r0, r4
   1977c:      	bl	0xc830 <wl_resource_from_link@plt> @ imm = #-0xcf54
   19780:      	mov	r7, r0
   19784:      	bl	0xc4d0 <wl_resource_get_client@plt> @ imm = #-0xd2bc
   19788:      	cmp	r10, r0
   1978c:      	bne	0x19764 <wlxs_shell_install_plugin+0x4b8> @ imm = #-0x30
   19790:      	cmp	r11, #0
   19794:      	mov	r2, r7
   19798:      	ldr	r0, [r8]
   1979c:      	movne	r1, #0
   197a0:      	moveq	r1, #1
   197a4:      	bl	0xca40 <wl_resource_post_event@plt> @ imm = #-0xcd6c
   197a8:      	b	0x19764 <wlxs_shell_install_plugin+0x4b8> @ imm = #-0x4c
   197ac:      	ldr	lr, [pc, #0x70]         @ 0x19824 <wlxs_shell_install_plugin+0x578>
   197b0:      	movw	r2, #0x1c5
   197b4:      	ldr	r9, [pc, #0x6c]         @ 0x19828 <wlxs_shell_install_plugin+0x57c>
   197b8:      	add	r0, pc, lr
   197bc:      	add	r1, pc, r9
   197c0:      	bl	0x1ea54 <npe_abort>     @ imm = #0x528c
   197c4:      	ldr	r8, [pc, #0x60]         @ 0x1982c <wlxs_shell_install_plugin+0x580>
   197c8:      	movw	r2, #0x1cd
   197cc:      	ldr	r3, [pc, #0x5c]         @ 0x19830 <wlxs_shell_install_plugin+0x584>
   197d0:      	add	r0, pc, r8
   197d4:      	add	r1, pc, r3
   197d8:      	bl	0x1ea54 <npe_abort>     @ imm = #0x5274
   197dc:      	ldr	r0, [pc, #0x50]         @ 0x19834 <wlxs_shell_install_plugin+0x588>
   197e0:      	movw	r2, #0x1c5
   197e4:      	ldr	r1, [pc, #0x4c]         @ 0x19838 <wlxs_shell_install_plugin+0x58c>
   197e8:      	add	r0, pc, r0
   197ec:      	add	r1, pc, r1
   197f0:      	bl	0x1ea54 <npe_abort>     @ imm = #0x525c
   197f4:      	ldr	r6, [pc, #0x40]         @ 0x1983c <wlxs_shell_install_plugin+0x590>
   197f8:      	movw	r2, #0x1a7
   197fc:      	ldr	r5, [pc, #0x3c]         @ 0x19840 <wlxs_shell_install_plugin+0x594>
   19800:      	add	r0, pc, r6
   19804:      	add	r1, pc, r5
   19808:      	bl	0x1ea54 <npe_abort>     @ imm = #0x5244
   1980c:      	strheq	r6, [r0], -r8
   19810:      	andeq	r8, r0, r0, lsl #21
   19814:      	strheq	r8, [r0], -r12
   19818:      	andeq	r8, r0, r12, asr #19
   1981c:      	strdeq	r8, r9, [r0], -r0
   19820:      	strheq	r8, [r0], -r4
   19824:      	andeq	r6, r0, r0
   19828:      	andeq	r8, r0, r8, asr #17
   1982c:      	strdeq	r7, r8, [r0], -r4
   19830:      	strheq	r8, [r0], -r0
   19834:      	andeq	r8, r0, r8, lsr #17
   19838:      	muleq	r0, r8, r8
   1983c:      	muleq	r0, r0, r8
   19840:      	andeq	r8, r0, r0, lsl #17
   19844:      	push	{r4, r5, r6, lr}
   19848:      	add	r5, r0, #8
   1984c:      	mov	r4, r0
   19850:      	mov	r6, r1
   19854:      	mov	r0, r5
   19858:      	bl	0xc6d4 <wl_list_remove@plt> @ imm = #-0xd18c
   1985c:      	mov	r0, r5
   19860:      	bl	0xc590 <wl_list_init@plt> @ imm = #-0xd2d8
   19864:      	cmp	r6, #0
   19868:      	mov	r1, #0
   1986c:      	str	r1, [r4]
   19870:      	str	r1, [r4, #0x4]
   19874:      	beq	0x19888 <wlxs_shell_install_plugin+0x5dc> @ imm = #0xc
   19878:      	ldr	r0, [r4, #0x14]
   1987c:      	cmp	r0, r1
   19880:      	beq	0x19888 <wlxs_shell_install_plugin+0x5dc> @ imm = #0x0
   19884:      	bl	0xca40 <wl_resource_post_event@plt> @ imm = #-0xce4c
   19888:      	ldr	r3, [r4, #0x44]
   1988c:      	mov	r2, #0
   19890:      	str	r2, [r4, #0x14]
   19894:      	bic	r0, r3, #1
   19898:      	str	r0, [r4, #0x44]
   1989c:      	pop	{r4, r5, r6, pc}
   198a0:      	push	{r3, r4, r5, r6, r7, lr}
   198a4:      	mov	r4, r0
   198a8:      	ldr	r3, [r0, #0x14]
   198ac:      	cmp	r3, #0
   198b0:      	beq	0x199ec <wlxs_shell_install_plugin+0x740> @ imm = #0x134
   198b4:      	add	r5, r0, #104
   198b8:      	add	r0, r0, #176
   198bc:      	mov	r1, r5
   198c0:      	bl	0xc578 <wl_list_insert_list@plt> @ imm = #-0xd350
   198c4:      	mov	r0, r5
   198c8:      	bl	0xc590 <wl_list_init@plt> @ imm = #-0xd340
   198cc:      	ldr	r0, [r4, #0x94]
   198d0:      	tst	r0, #1
   198d4:      	bne	0x19954 <wlxs_shell_install_plugin+0x6a8> @ imm = #0x78
   198d8:      	add	r5, r4, #112
   198dc:      	add	r0, r4, #184
   198e0:      	mov	r1, r5
   198e4:      	bl	0x17f20 <wlxs_region_union_region> @ imm = #-0x19cc
   198e8:      	mov	r0, r5
   198ec:      	bl	0x174d8 <wlxs_region_clear> @ imm = #-0x241c
   198f0:      	ldr	r0, [r4, #0x94]
   198f4:      	tst	r0, #4
   198f8:      	bne	0x199c4 <wlxs_shell_install_plugin+0x718> @ imm = #0xc4
   198fc:      	tst	r0, #2
   19900:      	bne	0x199a8 <wlxs_shell_install_plugin+0x6fc> @ imm = #0xa0
   19904:      	ldr	lr, [r4, #0x8]
   19908:      	ldr	r2, [r4, #0xdc]
   1990c:      	lsrs	r12, lr, #2
   19910:      	orr	r1, r2, r0
   19914:      	str	r1, [r4, #0xdc]
   19918:      	popeq	{r3, r4, r5, r6, r7, pc}
   1991c:      	ldr	r4, [r4, #0x10]
   19920:      	mov	r1, #0
   19924:      	mov	r3, r1
   19928:      	ldr	r0, [r4, r1, lsl #2]
   1992c:      	cmp	r0, #0
   19930:      	addne	lr, r0, #20
   19934:      	addne	r2, r0, #28
   19938:      	ldmne	lr, {r0, r1}
   1993c:      	stmne	r2, {r0, r1}
   19940:      	add	r3, r3, #1
   19944:      	cmp	r3, r12
   19948:      	mov	r1, r3
   1994c:      	bne	0x19928 <wlxs_shell_install_plugin+0x67c> @ imm = #-0x2c
   19950:      	pop	{r3, r4, r5, r6, r7, pc}
   19954:      	ldr	r5, [r4, #0x64]
   19958:      	add	r0, r4, #152
   1995c:      	mov	r1, #1
   19960:      	ldr	r7, [r4, #0x50]
   19964:      	ldr	r6, [r4, #0x54]
   19968:      	bl	0x19844 <wlxs_shell_install_plugin+0x598> @ imm = #-0x12c
   1996c:      	cmp	r5, #0
   19970:      	beq	0x19980 <wlxs_shell_install_plugin+0x6d4> @ imm = #0x8
   19974:      	mov	r0, r5
   19978:      	add	r1, r4, #160
   1997c:      	bl	0xc800 <wl_resource_add_destroy_listener@plt> @ imm = #-0xd184
   19980:      	ldr	r2, [r4, #0xdc]
   19984:      	add	r0, r4, #80
   19988:      	str	r5, [r4, #0xac]
   1998c:      	mov	r1, #0
   19990:      	orr	r12, r2, #1
   19994:      	str	r7, [r4, #0x98]
   19998:      	str	r6, [r4, #0x9c]
   1999c:      	str	r12, [r4, #0xdc]
   199a0:      	bl	0x19844 <wlxs_shell_install_plugin+0x598> @ imm = #-0x164
   199a4:      	b	0x198d8 <wlxs_shell_install_plugin+0x62c> @ imm = #-0xd4
   199a8:      	add	r0, r4, #208
   199ac:      	add	r1, r4, #136
   199b0:      	bl	0xc5a8 <wl_array_copy@plt> @ imm = #-0xd410
   199b4:      	ldr	r3, [r4, #0x94]
   199b8:      	bic	r0, r3, #2
   199bc:      	str	r0, [r4, #0x94]
   199c0:      	b	0x19904 <wlxs_shell_install_plugin+0x658> @ imm = #-0xc4
   199c4:      	add	r5, r4, #124
   199c8:      	add	r0, r4, #196
   199cc:      	mov	r1, r5
   199d0:      	bl	0x174a0 <wlxs_region_swap> @ imm = #-0x2538
   199d4:      	mov	r0, r5
   199d8:      	bl	0x174d8 <wlxs_region_clear> @ imm = #-0x2508
   199dc:      	ldr	r1, [r4, #0x94]
   199e0:      	bic	r0, r1, #4
   199e4:      	str	r0, [r4, #0x94]
   199e8:      	b	0x198fc <wlxs_shell_install_plugin+0x650> @ imm = #-0xf4
   199ec:      	ldr	r4, [pc, #0x18]         @ 0x19a0c <wlxs_shell_install_plugin+0x760>
   199f0:      	movw	r2, #0x332
   199f4:      	ldr	r6, [pc, #0x14]         @ 0x19a10 <wlxs_shell_install_plugin+0x764>
   199f8:      	ldr	r7, [pc, #0x14]         @ 0x19a14 <wlxs_shell_install_plugin+0x768>
   199fc:      	add	r0, pc, r4
   19a00:      	add	r1, pc, r6
   19a04:      	add	r3, pc, r7
   19a08:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xd348
   19a0c:      	ldrdeq	r8, r9, [r0], -r4
   19a10:      	andeq	r8, r0, r4, lsl #13
   19a14:      	andeq	r8, r0, r12, ror #8
   19a18:      	ldr	r2, [pc, #0x14]         @ 0x19a34 <wlxs_shell_install_plugin+0x788>
   19a1c:      	mov	r0, #1
   19a20:      	ldr	r1, [pc, #0x10]         @ 0x19a38 <wlxs_shell_install_plugin+0x78c>
   19a24:      	add	r3, pc, r2
   19a28:      	add	r1, pc, r1
   19a2c:      	add	r2, r3, #24
   19a30:      	b	0x1e8a0 <wlxs_log>      @ imm = #0x4e68
   19a34:      	andeq	r8, r0, r12, asr #8
   19a38:      	andeq	r7, r0, r8, asr #25
   19a3c:      	push	{r3, lr}
   19a40:      	bl	0xc9d4 <wl_resource_get_link@plt> @ imm = #-0xd074
   19a44:      	pop	{r3, lr}
   19a48:      	b	0xc6d4 <wl_list_remove@plt> @ imm = #-0xd37c
   19a4c:      	push	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
   19a50:      	mov	r9, r0
   19a54:      	ldr	r0, [r0, #0x28]
   19a58:      	sub	sp, sp, #36
   19a5c:      	mov	r5, r1
   19a60:      	mov	r6, r2
   19a64:      	cmp	r0, #0
   19a68:      	mov	r7, r3
   19a6c:      	ldrb	r8, [sp, #0x48]
   19a70:      	beq	0x19b00 <wlxs_shell_install_plugin+0x854> @ imm = #0x88
   19a74:      	bl	0x14e70 <wlxs_buffer_has_alpha> @ imm = #-0x4c0c
   19a78:      	cmp	r0, #0
   19a7c:      	bne	0x19b00 <wlxs_shell_install_plugin+0x854> @ imm = #0x7c
   19a80:      	ldr	r10, [r9, #0x24]
   19a84:      	mov	r0, r7
   19a88:      	ldr	r4, [r9, #0x20]
   19a8c:      	mov	r1, r5
   19a90:      	add	r11, r6, r10
   19a94:      	mov	r2, r6
   19a98:      	str	r11, [sp]
   19a9c:      	add	r3, r5, r4
   19aa0:      	bl	0x17e5c <wlxs_region_union> @ imm = #-0x1c4c
   19aa4:      	ldr	r0, [r9, #0x8]
   19aa8:      	lsrs	r3, r0, #2
   19aac:      	beq	0x19af8 <wlxs_shell_install_plugin+0x84c> @ imm = #0x44
   19ab0:      	mov	r2, #0
   19ab4:      	mov	r10, r2
   19ab8:      	ldr	r1, [r9, #0x10]
   19abc:      	mov	r3, r7
   19ac0:      	ldr	r12, [r1, r2, lsl #2]
   19ac4:      	cmp	r12, #0
   19ac8:      	beq	0x19ae8 <wlxs_shell_install_plugin+0x83c> @ imm = #0x18
   19acc:      	ldm	r12, {r1, r2}
   19ad0:      	ldr	r0, [r12, #0xc]
   19ad4:      	add	r1, r5, r1
   19ad8:      	add	r2, r6, r2
   19adc:      	str	r8, [sp]
   19ae0:      	bl	0x19a4c <wlxs_shell_install_plugin+0x7a0> @ imm = #-0x9c
   19ae4:      	ldr	r0, [r9, #0x8]
   19ae8:      	add	r10, r10, #1
   19aec:      	cmp	r10, r0, lsr #2
   19af0:      	mov	r2, r10
   19af4:      	blo	0x19ab8 <wlxs_shell_install_plugin+0x80c> @ imm = #-0x44
   19af8:      	add	sp, sp, #36
   19afc:      	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}
   19b00:      	cmp	r8, #0
   19b04:      	add	r4, r9, #68
   19b08:      	bne	0x19b8c <wlxs_shell_install_plugin+0x8e0> @ imm = #0x7c
   19b0c:      	mov	r0, r4
   19b10:      	add	r1, sp, #12
   19b14:      	bl	0x184bc <wlxs_region_rectangles> @ imm = #-0x1660
   19b18:      	ldr	r3, [sp, #0xc]
   19b1c:      	cmp	r3, #0
   19b20:      	mov	r10, r0
   19b24:      	ble	0x19aa4 <wlxs_shell_install_plugin+0x7f8> @ imm = #-0x88
   19b28:      	add	r4, sp, #16
   19b2c:      	mov	r11, #0
   19b30:      	add	r12, r10, r11, lsl #4
   19b34:      	add	r11, r11, #1
   19b38:      	ldm	r12, {r0, r1, r2, r3}
   19b3c:      	stm	r4, {r0, r1, r2, r3}
   19b40:      	mov	r0, r7
   19b44:      	ldr	lr, [sp, #0x10]
   19b48:      	mov	r1, r4
   19b4c:      	ldr	r12, [sp, #0x14]
   19b50:      	ldr	r2, [sp, #0x18]
   19b54:      	add	lr, lr, r5
   19b58:      	ldr	r3, [sp, #0x1c]
   19b5c:      	add	r12, r12, r6
   19b60:      	str	lr, [sp, #0x10]
   19b64:      	add	r2, r2, r5
   19b68:      	add	lr, r3, r6
   19b6c:      	str	r12, [sp, #0x14]
   19b70:      	str	r2, [sp, #0x18]
   19b74:      	str	lr, [sp, #0x1c]
   19b78:      	bl	0x17ec4 <wlxs_region_union_rect> @ imm = #-0x1cbc
   19b7c:      	ldr	r0, [sp, #0xc]
   19b80:      	cmp	r0, r11
   19b84:      	bgt	0x19b30 <wlxs_shell_install_plugin+0x884> @ imm = #-0x5c
   19b88:      	b	0x19aa4 <wlxs_shell_install_plugin+0x7f8> @ imm = #-0xec
   19b8c:      	mov	r0, r4
   19b90:      	bl	0x17990 <wlxs_region_capacity> @ imm = #-0x2208
   19b94:      	cmp	r0, #0
   19b98:      	beq	0x19a80 <wlxs_shell_install_plugin+0x7d4> @ imm = #-0x120
   19b9c:      	b	0x19b0c <wlxs_shell_install_plugin+0x860> @ imm = #-0x98
   19ba0:      	push	{r4, r5, r6, r7, r8, lr}
   19ba4:      	mov	r0, r1
   19ba8:      	mov	r7, r2
   19bac:      	mov	r6, r3
   19bb0:      	ldr	r5, [sp, #0x18]
   19bb4:      	ldr	r4, [sp, #0x1c]
   19bb8:      	bl	0xc674 <wl_resource_get_user_data@plt> @ imm = #-0xd54c
   19bbc:      	mov	r1, r7
   19bc0:      	mov	r2, r6
   19bc4:      	mov	r3, r5
   19bc8:      	str	r4, [sp, #0x18]
   19bcc:      	pop	{r4, r5, r6, r7, r8, lr}
   19bd0:      	add	r0, r0, #112
   19bd4:      	b	0x17e5c <wlxs_region_union> @ imm = #-0x1d80
   19bd8:      	mov	r0, r1
   19bdc:      	b	0xc614 <wl_resource_destroy@plt> @ imm = #-0xd5d0
   19be0:      	mov	r0, r1
   19be4:      	b	0xc614 <wl_resource_destroy@plt> @ imm = #-0xd5d8
   19be8:      	push	{r4, r5, r6, r7, r8, lr}
   19bec:      	add	r4, r0, #56
   19bf0:      	mov	r5, r0
   19bf4:      	add	r7, r0, #32
   19bf8:      	mov	r0, r4
   19bfc:      	mov	r8, r1
   19c00:      	bl	0xc65c <wl_array_release@plt> @ imm = #-0xd5ac
   19c04:      	mov	r0, r4
   19c08:      	bl	0xc968 <wl_array_init@plt> @ imm = #-0xd2a8
   19c0c:      	add	r6, r5, #44
   19c10:      	mov	r1, r8
   19c14:      	mov	r0, r5
   19c18:      	bl	0x19844 <wlxs_shell_install_plugin+0x598> @ imm = #-0x3dc
   19c1c:      	mov	r0, r7
   19c20:      	bl	0x174d8 <wlxs_region_clear> @ imm = #-0x2750
   19c24:      	mov	r0, r6
   19c28:      	bl	0x174d8 <wlxs_region_clear> @ imm = #-0x2758
   19c2c:      	ldr	r0, [r5, #0x1c]
   19c30:      	ldr	r3, [r5, #0x44]
   19c34:      	cmp	r0, #0
   19c38:      	bic	r1, r3, #4
   19c3c:      	str	r1, [r5, #0x44]
   19c40:      	beq	0x19ca8 <wlxs_shell_install_plugin+0x9fc> @ imm = #0x60
   19c44:      	add	r5, r5, #24
   19c48:      	ldr	r4, [r0, #0x4]
   19c4c:      	cmp	r5, r0
   19c50:      	bne	0x19c60 <wlxs_shell_install_plugin+0x9b4> @ imm = #0x8
   19c54:      	b	0x19c7c <wlxs_shell_install_plugin+0x9d0> @ imm = #0x20
   19c58:      	mov	r0, r4
   19c5c:      	mov	r4, r2
   19c60:      	bl	0xc830 <wl_resource_from_link@plt> @ imm = #-0xd438
   19c64:      	bl	0xc614 <wl_resource_destroy@plt> @ imm = #-0xd658
   19c68:      	cmp	r4, #0
   19c6c:      	beq	0x19c90 <wlxs_shell_install_plugin+0x9e4> @ imm = #0x1c
   19c70:      	cmp	r5, r4
   19c74:      	ldr	r2, [r4, #0x4]
   19c78:      	bne	0x19c58 <wlxs_shell_install_plugin+0x9ac> @ imm = #-0x28
   19c7c:      	mov	r0, r7
   19c80:      	bl	0x173c0 <wlxs_region_fini> @ imm = #-0x28c8
   19c84:      	mov	r0, r6
   19c88:      	pop	{r4, r5, r6, r7, r8, lr}
   19c8c:      	b	0x173c0 <wlxs_region_fini> @ imm = #-0x28d4
   19c90:      	ldr	r0, [pc, #0x28]         @ 0x19cc0 <wlxs_shell_install_plugin+0xa14>
   19c94:      	mov	r2, #150
   19c98:      	ldr	r12, [pc, #0x24]        @ 0x19cc4 <wlxs_shell_install_plugin+0xa18>
   19c9c:      	add	r0, pc, r0
   19ca0:      	add	r1, pc, r12
   19ca4:      	bl	0x1ea54 <npe_abort>     @ imm = #0x4da8
   19ca8:      	ldr	lr, [pc, #0x18]         @ 0x19cc8 <wlxs_shell_install_plugin+0xa1c>
   19cac:      	mov	r2, #150
   19cb0:      	ldr	r8, [pc, #0x14]         @ 0x19ccc <wlxs_shell_install_plugin+0xa20>
   19cb4:      	add	r0, pc, lr
   19cb8:      	add	r1, pc, r8
   19cbc:      	bl	0x1ea54 <npe_abort>     @ imm = #0x4d90
   19cc0:      	andeq	r8, r0, r0, asr #8
   19cc4:      	andeq	r8, r0, r4, ror #7
   19cc8:      	andeq	r7, r0, r0, lsl r3
   19ccc:      	andeq	r8, r0, r12, asr #7
   19cd0:      	push	{r4, lr}
   19cd4:      	mov	r4, r0
   19cd8:      	add	r0, r0, #56
   19cdc:      	bl	0xc968 <wl_array_init@plt> @ imm = #-0xd37c
   19ce0:      	add	r0, r4, #24
   19ce4:      	bl	0xc590 <wl_list_init@plt> @ imm = #-0xd75c
   19ce8:      	add	r0, r4, #8
   19cec:      	bl	0xc590 <wl_list_init@plt> @ imm = #-0xd764
   19cf0:      	ldr	r3, [pc, #0x20]         @ 0x19d18 <wlxs_shell_install_plugin+0xa6c>
   19cf4:      	add	r0, r4, #32
   19cf8:      	add	r1, pc, r3
   19cfc:      	str	r1, [r4, #0x10]
   19d00:      	bl	0x1737c <wlxs_region_init> @ imm = #-0x298c
   19d04:      	add	r0, r4, #44
   19d08:      	bl	0x1737c <wlxs_region_init> @ imm = #-0x2994
   19d0c:      	mov	r0, #0
   19d10:      	str	r0, [r4, #0x14]
   19d14:      	pop	{r4, pc}
   19d18:      	ldrdeq	r0, r1, [r0], -r8
   19d1c:      	push	{r3, r4, r5, lr}
   19d20:      	mov	r0, r1
   19d24:      	mov	r5, r2
   19d28:      	bl	0xc674 <wl_resource_get_user_data@plt> @ imm = #-0xd6bc
   19d2c:      	cmp	r5, #0
   19d30:      	mov	r4, r0
   19d34:      	beq	0x19d80 <wlxs_shell_install_plugin+0xad4> @ imm = #0x44
   19d38:      	mov	r0, r5
   19d3c:      	add	r5, r4, #124
   19d40:      	bl	0xc674 <wl_resource_get_user_data@plt> @ imm = #-0xd6d4
   19d44:      	mov	r1, r0
   19d48:      	mov	r0, r5
   19d4c:      	bl	0x1740c <wlxs_region_copy> @ imm = #-0x2948
   19d50:      	mov	r0, r5
   19d54:      	bl	0x18544 <wlxs_region_empty> @ imm = #-0x1818
   19d58:      	cmp	r0, #0
   19d5c:      	bne	0x19d70 <wlxs_shell_install_plugin+0xac4> @ imm = #0xc
   19d60:      	ldr	r3, [r4, #0x94]
   19d64:      	orr	r0, r3, #4
   19d68:      	str	r0, [r4, #0x94]
   19d6c:      	pop	{r3, r4, r5, pc}
   19d70:      	mov	r0, r5
   19d74:      	mov	r1, #1
   19d78:      	bl	0x1799c <wlxs_region_reserve> @ imm = #-0x23e4
   19d7c:      	b	0x19d60 <wlxs_shell_install_plugin+0xab4> @ imm = #-0x24
   19d80:      	add	r0, r0, #124
   19d84:      	bl	0x174e4 <wlxs_region_reset> @ imm = #-0x28a8
   19d88:      	b	0x19d60 <wlxs_shell_install_plugin+0xab4> @ imm = #-0x30
   19d8c:      	push	{r4, r5, r6, r7, r8, r9, r10, lr}
   19d90:      	sub	sp, sp, #8
   19d94:      	mov	r9, r3
   19d98:      	mov	r5, r0
   19d9c:      	ldr	r10, [sp, #0x28]
   19da0:      	mov	r6, r1
   19da4:      	mov	r7, r2
   19da8:      	cmp	r10, #0
   19dac:      	cmpne	r3, #0
   19db0:      	beq	0x19e80 <wlxs_shell_install_plugin+0xbd4> @ imm = #0xc8
   19db4:      	ldr	r3, [r0, #0x14]
   19db8:      	cmp	r3, #0
   19dbc:      	beq	0x19dc4 <wlxs_shell_install_plugin+0xb18> @ imm = #0x0
   19dc0:      	ldr	r3, [r3, #0x8]
   19dc4:      	cmp	r3, #0
   19dc8:      	beq	0x19de4 <wlxs_shell_install_plugin+0xb38> @ imm = #0x14
   19dcc:      	ldr	r2, [r3, #0x28]
   19dd0:      	cmp	r2, #0
   19dd4:      	beq	0x19e80 <wlxs_shell_install_plugin+0xbd4> @ imm = #0xa4
   19dd8:      	ldr	r3, [r3, #0x14]
   19ddc:      	cmp	r3, #0
   19de0:      	bne	0x19dc0 <wlxs_shell_install_plugin+0xb14> @ imm = #-0x28
   19de4:      	ldr	r3, [r5, #0x1c]
   19de8:      	cmp	r3, #0
   19dec:      	beq	0x19e68 <wlxs_shell_install_plugin+0xbbc> @ imm = #0x74
   19df0:      	add	r8, r5, #24
   19df4:      	sub	r4, r3, #4
   19df8:      	cmp	r8, r3
   19dfc:      	beq	0x19e44 <wlxs_shell_install_plugin+0xb98> @ imm = #0x40
   19e00:      	str	r10, [sp]
   19e04:      	mov	r0, r4
   19e08:      	ldr	r12, [r4]
   19e0c:      	mov	r1, r6
   19e10:      	mov	r2, r7
   19e14:      	mov	r3, r9
   19e18:      	subs	lr, r5, r12
   19e1c:      	rsbs	r12, lr, #0
   19e20:      	adcs	lr, r12, lr
   19e24:      	str	lr, [sp, #0x4]
   19e28:      	bl	0x1cb18 <wlxs_view_get_transformed_bounding_rect+0x8c> @ imm = #0x2ce8
   19e2c:      	ldr	r4, [r4, #0x8]
   19e30:      	cmp	r4, #0
   19e34:      	beq	0x19e88 <wlxs_shell_install_plugin+0xbdc> @ imm = #0x4c
   19e38:      	cmp	r8, r4
   19e3c:      	sub	r4, r4, #4
   19e40:      	bne	0x19e00 <wlxs_shell_install_plugin+0xb54> @ imm = #-0x48
   19e44:      	ldr	r0, [r5, #0x14]
   19e48:      	cmp	r0, #0
   19e4c:      	beq	0x19e80 <wlxs_shell_install_plugin+0xbd4> @ imm = #0x2c
   19e50:      	ldm	r0, {r1, r2, r5}
   19e54:      	add	r6, r6, r1
   19e58:      	add	r7, r7, r2
   19e5c:      	ldr	r3, [r5, #0x1c]
   19e60:      	cmp	r3, #0
   19e64:      	bne	0x19df0 <wlxs_shell_install_plugin+0xb44> @ imm = #-0x7c
   19e68:      	ldr	r10, [pc, #0x30]        @ 0x19ea0 <wlxs_shell_install_plugin+0xbf4>
   19e6c:      	mov	r2, #234
   19e70:      	ldr	r9, [pc, #0x2c]         @ 0x19ea4 <wlxs_shell_install_plugin+0xbf8>
   19e74:      	add	r0, pc, r10
   19e78:      	add	r1, pc, r9
   19e7c:      	bl	0x1ea54 <npe_abort>     @ imm = #0x4bd0
   19e80:      	add	sp, sp, #8
   19e84:      	pop	{r4, r5, r6, r7, r8, r9, r10, pc}
   19e88:      	ldr	r1, [pc, #0x18]         @ 0x19ea8 <wlxs_shell_install_plugin+0xbfc>
   19e8c:      	mov	r2, #234
   19e90:      	ldr	r5, [pc, #0x14]         @ 0x19eac <wlxs_shell_install_plugin+0xc00>
   19e94:      	add	r0, pc, r1
   19e98:      	add	r1, pc, r5
   19e9c:      	bl	0x1ea54 <npe_abort>     @ imm = #0x4bb0
   19ea0:      	strdeq	r8, r9, [r0], -r12
   19ea4:      	andeq	r8, r0, r12, lsl #4
   19ea8:      	andeq	r8, r0, r4, lsr #4
   19eac:      	andeq	r8, r0, r12, ror #3
   19eb0:      	push	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
   19eb4:      	add	r1, r1, #32
   19eb8:      	ldr	r9, [r0, #0x28]
   19ebc:      	sub	sp, sp, #44
   19ec0:      	mov	r5, r0
   19ec4:      	cmp	r9, #0
   19ec8:      	beq	0x19fc4 <wlxs_shell_install_plugin+0xd18> @ imm = #0xf4
   19ecc:      	ldr	r3, [r9, #0xc]
   19ed0:      	cmp	r3, #0
   19ed4:      	beq	0x19fc4 <wlxs_shell_install_plugin+0xd18> @ imm = #0xe8
   19ed8:      	str	r1, [sp, #0x1c]
   19edc:      	add	r1, sp, #36
   19ee0:      	ldr	r0, [sp, #0x1c]
   19ee4:      	bl	0x184bc <wlxs_region_rectangles> @ imm = #-0x1a30
   19ee8:      	mov	r4, r0
   19eec:      	ldr	r0, [r9, #0xc]
   19ef0:      	bl	0xc6b0 <wl_shm_buffer_get@plt> @ imm = #-0xd848
   19ef4:      	mov	r7, r0
   19ef8:      	ldr	r0, [sp, #0x24]
   19efc:      	cmp	r0, #0
   19f00:      	ble	0x19fb4 <wlxs_shell_install_plugin+0xd08> @ imm = #0xac
   19f04:      	add	r4, r4, #16
   19f08:      	ldr	r12, [r5, #0x24]
   19f0c:      	mov	r1, #0
   19f10:      	ldr	r3, [r5, #0x20]
   19f14:      	mov	r2, r1
   19f18:      	sub	r0, r4, #16
   19f1c:      	str	r12, [sp]
   19f20:      	bl	0x1721c <wlxs_rect_intersect> @ imm = #-0x2d0c
   19f24:      	cmp	r0, #0
   19f28:      	beq	0x19f9c <wlxs_shell_install_plugin+0xcf0> @ imm = #0x6c
   19f2c:      	ldmdb	r4, {r6, r8, r11}
   19f30:      	subs	r0, r7, #0
   19f34:      	ldr	r10, [r4, #-0x10]
   19f38:      	rsb	r11, r6, r11
   19f3c:      	rsb	r8, r10, r8
   19f40:      	beq	0x19f84 <wlxs_shell_install_plugin+0xcd8> @ imm = #0x3c
   19f44:      	bl	0xcb18 <wl_shm_buffer_get_stride@plt> @ imm = #-0xd434
   19f48:      	mov	r2, r0
   19f4c:      	mov	r0, r7
   19f50:      	str	r2, [sp, #0x18]
   19f54:      	bl	0xc4dc <wl_shm_buffer_get_data@plt> @ imm = #-0xda80
   19f58:      	ldr	r1, [sp, #0x18]
   19f5c:      	mov	r2, r6
   19f60:      	str	r6, [sp]
   19f64:      	mov	r3, r10
   19f68:      	str	r8, [sp, #0x4]
   19f6c:      	str	r1, [sp, #0xc]
   19f70:      	mov	r1, r10
   19f74:      	str	r11, [sp, #0x8]
   19f78:      	str	r0, [sp, #0x10]
   19f7c:      	mov	r0, r9
   19f80:      	bl	0x149c8 <wlxs_buffer_load> @ imm = #-0x55c0
   19f84:      	str	r11, [sp]
   19f88:      	mov	r1, r10
   19f8c:      	mov	r2, r6
   19f90:      	mov	r3, r8
   19f94:      	mov	r0, r5
   19f98:      	bl	0x19d8c <wlxs_shell_install_plugin+0xae0> @ imm = #-0x214
   19f9c:      	ldr	r6, [sp, #0x24]
   19fa0:      	add	r4, r4, #16
   19fa4:      	sub	lr, r6, #1
   19fa8:      	str	lr, [sp, #0x24]
   19fac:      	cmp	lr, #0
   19fb0:      	bgt	0x19f08 <wlxs_shell_install_plugin+0xc5c> @ imm = #-0xb0
   19fb4:      	ldr	r0, [sp, #0x1c]
   19fb8:      	bl	0x174d8 <wlxs_region_clear> @ imm = #-0x2ae8
   19fbc:      	add	sp, sp, #44
   19fc0:      	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}
   19fc4:      	str	r1, [sp, #0x1c]
   19fc8:      	ldr	r0, [sp, #0x1c]
   19fcc:      	bl	0x174d8 <wlxs_region_clear> @ imm = #-0x2afc
   19fd0:      	add	sp, sp, #44
   19fd4:      	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}
   19fd8:      	cmp	r0, #0
   19fdc:      	push	{r3, lr}
   19fe0:      	beq	0x19ff4 <wlxs_shell_install_plugin+0xd48> @ imm = #0xc
   19fe4:      	sub	r0, r0, #8
   19fe8:      	mov	r1, #0
   19fec:      	pop	{r3, lr}
   19ff0:      	b	0x19844 <wlxs_shell_install_plugin+0x598> @ imm = #-0x7b4
   19ff4:      	ldr	r0, [pc, #0x10]         @ 0x1a00c <wlxs_shell_install_plugin+0xd60>
   19ff8:      	mov	r2, #168
   19ffc:      	ldr	r1, [pc, #0xc]          @ 0x1a010 <wlxs_shell_install_plugin+0xd64>
   1a000:      	add	r0, pc, r0
   1a004:      	add	r1, pc, r1
   1a008:      	bl	0x1ea54 <npe_abort>     @ imm = #0x4a44
   1a00c:      	andeq	r5, r0, r4, lsr r9
   1a010:      	andeq	r8, r0, r0, lsl #1
   1a014:      	push	{r4, r5, r6, lr}
   1a018:      	subs	r6, r0, #0
   1a01c:      	popeq	{r4, r5, r6, pc}
   1a020:      	ldr	r3, [r6, #0x1c]
   1a024:      	cmp	r3, #0
   1a028:      	beq	0x1a094 <wlxs_shell_install_plugin+0xde8> @ imm = #0x64
   1a02c:      	add	r5, r6, #24
   1a030:      	sub	r4, r3, #4
   1a034:      	cmp	r5, r3
   1a038:      	beq	0x1a05c <wlxs_shell_install_plugin+0xdb0> @ imm = #0x1c
   1a03c:      	mov	r0, r4
   1a040:      	bl	0x1c1e0 <wlxs_surface_add_view+0xa0> @ imm = #0x2198
   1a044:      	ldr	r0, [r4, #0x8]
   1a048:      	cmp	r0, #0
   1a04c:      	beq	0x1a07c <wlxs_shell_install_plugin+0xdd0> @ imm = #0x28
   1a050:      	cmp	r5, r0
   1a054:      	sub	r4, r0, #4
   1a058:      	bne	0x1a03c <wlxs_shell_install_plugin+0xd90> @ imm = #-0x24
   1a05c:      	ldr	r1, [r6, #0x14]
   1a060:      	cmp	r1, #0
   1a064:      	beq	0x1a078 <wlxs_shell_install_plugin+0xdcc> @ imm = #0xc
   1a068:      	ldr	r6, [r1, #0x8]
   1a06c:      	cmp	r6, #0
   1a070:      	bne	0x1a020 <wlxs_shell_install_plugin+0xd74> @ imm = #-0x58
   1a074:      	pop	{r4, r5, r6, pc}
   1a078:      	pop	{r4, r5, r6, pc}
   1a07c:      	ldr	r2, [pc, #0x28]         @ 0x1a0ac <wlxs_shell_install_plugin+0xe00>
   1a080:      	ldr	r4, [pc, #0x28]         @ 0x1a0b0 <wlxs_shell_install_plugin+0xe04>
   1a084:      	add	r0, pc, r2
   1a088:      	mov	r2, #206
   1a08c:      	add	r1, pc, r4
   1a090:      	bl	0x1ea54 <npe_abort>     @ imm = #0x49bc
   1a094:      	ldr	r5, [pc, #0x18]         @ 0x1a0b4 <wlxs_shell_install_plugin+0xe08>
   1a098:      	mov	r2, #206
   1a09c:      	ldr	r6, [pc, #0x14]         @ 0x1a0b8 <wlxs_shell_install_plugin+0xe0c>
   1a0a0:      	add	r0, pc, r5
   1a0a4:      	add	r1, pc, r6
   1a0a8:      	bl	0x1ea54 <npe_abort>     @ imm = #0x49a4
   1a0ac:      	andeq	r8, r0, r4, lsr r0
   1a0b0:      	strdeq	r7, r8, [r0], -r8
   1a0b4:      	ldrdeq	r7, r8, [r0], -r0
   1a0b8:      	andeq	r7, r0, r0, ror #31
   1a0bc:      	push	{r4, r5, r6, r7, r8, lr}
   1a0c0:      	add	r7, r0, #68
   1a0c4:      	mov	r5, r0
   1a0c8:      	mov	r4, r1
   1a0cc:      	mov	r0, r7
   1a0d0:      	add	r6, r1, #44
   1a0d4:      	bl	0x18544 <wlxs_region_empty> @ imm = #-0x1b98
   1a0d8:      	cmp	r0, #0
   1a0dc:      	bne	0x1a11c <wlxs_shell_install_plugin+0xe70> @ imm = #0x38
   1a0e0:      	ldr	r2, [r5, #0x44]
   1a0e4:      	ldr	r3, [r4, #0x2c]
   1a0e8:      	cmp	r2, r3
   1a0ec:      	beq	0x1a150 <wlxs_shell_install_plugin+0xea4> @ imm = #0x5c
   1a0f0:      	mov	r0, r7
   1a0f4:      	mov	r1, r6
   1a0f8:      	bl	0x174a0 <wlxs_region_swap> @ imm = #-0x2c60
   1a0fc:      	mov	r0, r5
   1a100:      	bl	0x1a014 <wlxs_shell_install_plugin+0xd68> @ imm = #-0xf4
   1a104:      	mov	r0, r6
   1a108:      	bl	0x174d8 <wlxs_region_clear> @ imm = #-0x2c38
   1a10c:      	ldr	r12, [r4, #0x44]
   1a110:      	bic	r3, r12, #4
   1a114:      	str	r3, [r4, #0x44]
   1a118:      	pop	{r4, r5, r6, r7, r8, pc}
   1a11c:      	mov	r0, r6
   1a120:      	bl	0x18544 <wlxs_region_empty> @ imm = #-0x1be4
   1a124:      	cmp	r0, #0
   1a128:      	beq	0x1a0e0 <wlxs_shell_install_plugin+0xe34> @ imm = #-0x50
   1a12c:      	mov	r0, r7
   1a130:      	bl	0x17990 <wlxs_region_capacity> @ imm = #-0x27a8
   1a134:      	mov	r8, r0
   1a138:      	mov	r0, r6
   1a13c:      	bl	0x17990 <wlxs_region_capacity> @ imm = #-0x27b4
   1a140:      	subs	r1, r8, r0
   1a144:      	rsbs	r2, r1, #0
   1a148:      	adcs	r0, r2, r1
   1a14c:      	b	0x1a164 <wlxs_shell_install_plugin+0xeb8> @ imm = #0x10
   1a150:      	ldr	r0, [r5, #0x4c]
   1a154:      	ldr	r1, [r4, #0x34]
   1a158:      	bl	0xc530 <memcmp@plt>     @ imm = #-0xdc30
   1a15c:      	rsbs	r0, r0, #1
   1a160:      	movlo	r0, #0
   1a164:      	cmp	r0, #0
   1a168:      	bne	0x1a104 <wlxs_shell_install_plugin+0xe58> @ imm = #-0x6c
   1a16c:      	b	0x1a0f0 <wlxs_shell_install_plugin+0xe44> @ imm = #-0x84
   1a170:      	push	{r4, r5, r6, lr}
   1a174:      	mov	r5, r0
   1a178:      	bl	0xc674 <wl_resource_get_user_data@plt> @ imm = #-0xdb0c
   1a17c:      	ldr	r6, [pc, #0x84]         @ 0x1a208 <wlxs_shell_install_plugin+0xf5c>
   1a180:      	ldr	r1, [pc, #0x84]         @ 0x1a20c <wlxs_shell_install_plugin+0xf60>
   1a184:      	add	r6, pc, r6
   1a188:      	ldr	r2, [pc, #0x80]         @ 0x1a210 <wlxs_shell_install_plugin+0xf64>
   1a18c:      	ldr	r1, [r6, r1]
   1a190:      	add	r2, pc, r2
   1a194:      	mov	r3, r6
   1a198:      	mov	r4, r0
   1a19c:      	mov	r0, r5
   1a1a0:      	bl	0xc770 <wl_resource_instance_of@plt> @ imm = #-0xda38
   1a1a4:      	cmp	r0, #0
   1a1a8:      	beq	0x1a1e4 <wlxs_shell_install_plugin+0xf38> @ imm = #0x34
   1a1ac:      	cmp	r4, #0
   1a1b0:      	beq	0x1a1bc <wlxs_shell_install_plugin+0xf10> @ imm = #0x4
   1a1b4:      	mov	r0, r4
   1a1b8:      	pop	{r4, r5, r6, pc}
   1a1bc:      	mov	r0, r5
   1a1c0:      	bl	0xc9c8 <wl_resource_get_id@plt> @ imm = #-0xd800
   1a1c4:      	ldr	r12, [pc, #0x48]        @ 0x1a214 <wlxs_shell_install_plugin+0xf68>
   1a1c8:      	mov	r1, r4
   1a1cc:      	add	r2, pc, r12
   1a1d0:      	mov	r3, r0
   1a1d4:      	mov	r0, r5
   1a1d8:      	bl	0xc5cc <wl_resource_post_error@plt> @ imm = #-0xdc14
   1a1dc:      	mov	r0, r4
   1a1e0:      	pop	{r4, r5, r6, pc}
   1a1e4:      	ldr	r3, [pc, #0x2c]         @ 0x1a218 <wlxs_shell_install_plugin+0xf6c>
   1a1e8:      	movw	r2, #0x4d5
   1a1ec:      	ldr	r0, [pc, #0x28]         @ 0x1a21c <wlxs_shell_install_plugin+0xf70>
   1a1f0:      	ldr	r5, [pc, #0x28]         @ 0x1a220 <wlxs_shell_install_plugin+0xf74>
   1a1f4:      	add	r4, pc, r3
   1a1f8:      	add	r0, pc, r0
   1a1fc:      	add	r3, r4, #52
   1a200:      	add	r1, pc, r5
   1a204:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xdb44
   1a208:      	andeq	r1, r1, r0, lsr #17
   1a20c:      	andeq	r0, r0, r0, asr #4
   1a210:      	andeq	r1, r1, r8, lsr r7
   1a214:      	andeq	r7, r0, r8, ror #30
   1a218:      	andeq	r7, r0, r12, ror r12
   1a21c:      	andeq	r7, r0, r8, ror #29
   1a220:      	andeq	r7, r0, r4, lsl #29
   1a224:      	push	{r3, lr}
   1a228:      	mov	r0, r1
   1a22c:      	bl	0x1a170 <wlxs_shell_install_plugin+0xec4> @ imm = #-0xc4
   1a230:      	cmp	r0, #0
   1a234:      	movne	r3, #1
   1a238:      	strne	r3, [r0, #0x24]
   1a23c:      	pop	{r3, pc}
   1a240:      	push	{r3, r4, r5, lr}
   1a244:      	mov	r0, r1
   1a248:      	mov	r5, r2
   1a24c:      	mov	r4, r3
   1a250:      	bl	0x1a170 <wlxs_shell_install_plugin+0xec4> @ imm = #-0xe8
   1a254:      	cmp	r0, #0
   1a258:      	strne	r5, [r0, #0x14]
   1a25c:      	strne	r4, [r0, #0x18]
   1a260:      	pop	{r3, r4, r5, pc}
   1a264:      	push	{r4, r5, r6, r7, r8, lr}
   1a268:      	mov	r4, r0
   1a26c:      	ldr	r6, [r0, #0x8]
   1a270:      	mov	r8, r1
   1a274:      	mov	r1, r0
   1a278:      	mov	r7, r2
   1a27c:      	add	r5, r6, #136
   1a280:      	mov	r0, r5
   1a284:      	bl	0x1d7e0 <wlxs_array_contains_ptr> @ imm = #0x3554
   1a288:      	cmp	r0, #0
   1a28c:      	beq	0x1a2d8 <wlxs_shell_install_plugin+0x102c> @ imm = #0x44
   1a290:      	mov	r0, r5
   1a294:      	mov	r1, r4
   1a298:      	bl	0x1d750 <wlxs_array_remove_ptr> @ imm = #0x34b0
   1a29c:      	mov	r0, r5
   1a2a0:      	mov	r1, r8
   1a2a4:      	bl	0x1d870 <wlxs_array_find_ptr> @ imm = #0x35c4
   1a2a8:      	cmp	r0, #0
   1a2ac:      	blt	0x1a2fc <wlxs_shell_install_plugin+0x1050> @ imm = #0x48
   1a2b0:      	cmp	r7, #0
   1a2b4:      	mov	r2, r4
   1a2b8:      	addne	r1, r0, #1
   1a2bc:      	moveq	r1, r0
   1a2c0:      	mov	r0, r5
   1a2c4:      	bl	0x1d8fc <wlxs_array_insert_ptr> @ imm = #0x3630
   1a2c8:      	ldr	r2, [r6, #0x94]
   1a2cc:      	orr	r12, r2, #2
   1a2d0:      	str	r12, [r6, #0x94]
   1a2d4:      	pop	{r4, r5, r6, r7, r8, pc}
   1a2d8:      	ldr	r3, [pc, #0x40]         @ 0x1a320 <wlxs_shell_install_plugin+0x1074>
   1a2dc:      	movw	r2, #0x466
   1a2e0:      	ldr	r0, [pc, #0x3c]         @ 0x1a324 <wlxs_shell_install_plugin+0x1078>
   1a2e4:      	ldr	r4, [pc, #0x3c]         @ 0x1a328 <wlxs_shell_install_plugin+0x107c>
   1a2e8:      	add	r1, pc, r3
   1a2ec:      	add	r3, r1, #68
   1a2f0:      	add	r0, pc, r0
   1a2f4:      	add	r1, pc, r4
   1a2f8:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xdc38
   1a2fc:      	ldr	r5, [pc, #0x28]         @ 0x1a32c <wlxs_shell_install_plugin+0x1080>
   1a300:      	movw	r2, #0x469
   1a304:      	ldr	r7, [pc, #0x24]         @ 0x1a330 <wlxs_shell_install_plugin+0x1084>
   1a308:      	ldr	r8, [pc, #0x24]         @ 0x1a334 <wlxs_shell_install_plugin+0x1088>
   1a30c:      	add	r6, pc, r5
   1a310:      	add	r0, pc, r7
   1a314:      	add	r3, r6, #68
   1a318:      	add	r1, pc, r8
   1a31c:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xdc5c
   1a320:      	andeq	r7, r0, r8, lsl #23
   1a324:      	andeq	r7, r0, r0, ror lr
   1a328:      	muleq	r0, r0, sp
   1a32c:      	andeq	r7, r0, r4, ror #22
   1a330:      	andeq	r7, r0, r0, lsl #29
   1a334:      	andeq	r7, r0, r12, ror #26
   1a338:      	push	{r4, r5, r6, lr}
   1a33c:      	mov	r0, r1
   1a340:      	sub	sp, sp, #8
   1a344:      	mov	r4, r1
   1a348:      	mov	r5, r2
   1a34c:      	bl	0x1a170 <wlxs_shell_install_plugin+0xec4> @ imm = #-0x1e4
   1a350:      	subs	r6, r0, #0
   1a354:      	beq	0x1a3d0 <wlxs_shell_install_plugin+0x1124> @ imm = #0x74
   1a358:      	mov	r0, r5
   1a35c:      	bl	0xc674 <wl_resource_get_user_data@plt> @ imm = #-0xdcf0
   1a360:      	ldr	r12, [r6, #0x8]
   1a364:      	cmp	r12, #0
   1a368:      	beq	0x1a3ec <wlxs_shell_install_plugin+0x1140> @ imm = #0x7c
   1a36c:      	cmp	r0, #0
   1a370:      	beq	0x1a410 <wlxs_shell_install_plugin+0x1164> @ imm = #0x98
   1a374:      	cmp	r0, r12
   1a378:      	moveq	r1, #0
   1a37c:      	moveq	r0, r6
   1a380:      	moveq	r2, r1
   1a384:      	beq	0x1a3e0 <wlxs_shell_install_plugin+0x1134> @ imm = #0x54
   1a388:      	ldr	r1, [r0, #0x14]
   1a38c:      	cmp	r1, #0
   1a390:      	beq	0x1a3a0 <wlxs_shell_install_plugin+0x10f4> @ imm = #0x8
   1a394:      	ldr	r3, [r1, #0x8]
   1a398:      	cmp	r12, r3
   1a39c:      	beq	0x1a3d8 <wlxs_shell_install_plugin+0x112c> @ imm = #0x34
   1a3a0:      	mov	r0, r5
   1a3a4:      	bl	0xc9c8 <wl_resource_get_id@plt> @ imm = #-0xd9e4
   1a3a8:      	mov	r5, r0
   1a3ac:      	mov	r0, r4
   1a3b0:      	bl	0xc9c8 <wl_resource_get_id@plt> @ imm = #-0xd9f0
   1a3b4:      	ldr	r2, [pc, #0x78]         @ 0x1a434 <wlxs_shell_install_plugin+0x1188>
   1a3b8:      	mov	r3, r5
   1a3bc:      	mov	r1, #0
   1a3c0:      	add	r2, pc, r2
   1a3c4:      	str	r0, [sp]
   1a3c8:      	mov	r0, r4
   1a3cc:      	bl	0xc5cc <wl_resource_post_error@plt> @ imm = #-0xde08
   1a3d0:      	add	sp, sp, #8
   1a3d4:      	pop	{r4, r5, r6, pc}
   1a3d8:      	mov	r0, r6
   1a3dc:      	mov	r2, #0
   1a3e0:      	add	sp, sp, #8
   1a3e4:      	pop	{r4, r5, r6, lr}
   1a3e8:      	b	0x1a264 <wlxs_shell_install_plugin+0xfb8> @ imm = #-0x18c
   1a3ec:      	ldr	r6, [pc, #0x44]         @ 0x1a438 <wlxs_shell_install_plugin+0x118c>
   1a3f0:      	movw	r2, #0x498
   1a3f4:      	ldr	r3, [pc, #0x40]         @ 0x1a43c <wlxs_shell_install_plugin+0x1190>
   1a3f8:      	ldr	r5, [pc, #0x40]         @ 0x1a440 <wlxs_shell_install_plugin+0x1194>
   1a3fc:      	add	r12, pc, r6
   1a400:      	add	r0, pc, r3
   1a404:      	add	r3, r12, #84
   1a408:      	add	r1, pc, r5
   1a40c:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xdd4c
   1a410:      	ldr	r0, [pc, #0x2c]         @ 0x1a444 <wlxs_shell_install_plugin+0x1198>
   1a414:      	movw	r2, #0x499
   1a418:      	ldr	lr, [pc, #0x28]         @ 0x1a448 <wlxs_shell_install_plugin+0x119c>
   1a41c:      	ldr	r4, [pc, #0x28]         @ 0x1a44c <wlxs_shell_install_plugin+0x11a0>
   1a420:      	add	r1, pc, r0
   1a424:      	add	r3, r1, #84
   1a428:      	add	r0, pc, lr
   1a42c:      	add	r1, pc, r4
   1a430:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xdd70
   1a434:      	andeq	r7, r0, r0, ror #27
   1a438:      	andeq	r7, r0, r4, ror r10
   1a43c:      	muleq	r0, r0, pc
   1a440:      	andeq	r7, r0, r12, ror r12
   1a444:      	andeq	r7, r0, r0, asr r10
   1a448:      	andeq	r7, r0, r4, ror sp
   1a44c:      	andeq	r7, r0, r8, asr r12
   1a450:      	push	{r4, r5, r6, lr}
   1a454:      	mov	r0, r1
   1a458:      	sub	sp, sp, #8
   1a45c:      	mov	r4, r1
   1a460:      	mov	r5, r2
   1a464:      	bl	0x1a170 <wlxs_shell_install_plugin+0xec4> @ imm = #-0x2fc
   1a468:      	subs	r6, r0, #0
   1a46c:      	beq	0x1a4e4 <wlxs_shell_install_plugin+0x1238> @ imm = #0x70
   1a470:      	mov	r0, r5
   1a474:      	bl	0xc674 <wl_resource_get_user_data@plt> @ imm = #-0xde08
   1a478:      	ldr	r12, [r6, #0x8]
   1a47c:      	cmp	r12, #0
   1a480:      	beq	0x1a500 <wlxs_shell_install_plugin+0x1254> @ imm = #0x78
   1a484:      	cmp	r0, #0
   1a488:      	beq	0x1a524 <wlxs_shell_install_plugin+0x1278> @ imm = #0x94
   1a48c:      	cmp	r0, r12
   1a490:      	moveq	r0, r6
   1a494:      	moveq	r1, #0
   1a498:      	beq	0x1a4f0 <wlxs_shell_install_plugin+0x1244> @ imm = #0x50
   1a49c:      	ldr	r1, [r0, #0x14]
   1a4a0:      	cmp	r1, #0
   1a4a4:      	beq	0x1a4b4 <wlxs_shell_install_plugin+0x1208> @ imm = #0x8
   1a4a8:      	ldr	r3, [r1, #0x8]
   1a4ac:      	cmp	r12, r3
   1a4b0:      	beq	0x1a4ec <wlxs_shell_install_plugin+0x1240> @ imm = #0x34
   1a4b4:      	mov	r0, r5
   1a4b8:      	bl	0xc9c8 <wl_resource_get_id@plt> @ imm = #-0xdaf8
   1a4bc:      	mov	r5, r0
   1a4c0:      	mov	r0, r4
   1a4c4:      	bl	0xc9c8 <wl_resource_get_id@plt> @ imm = #-0xdb04
   1a4c8:      	ldr	r2, [pc, #0x78]         @ 0x1a548 <wlxs_shell_install_plugin+0x129c>
   1a4cc:      	mov	r3, r5
   1a4d0:      	mov	r1, #0
   1a4d4:      	add	r2, pc, r2
   1a4d8:      	str	r0, [sp]
   1a4dc:      	mov	r0, r4
   1a4e0:      	bl	0xc5cc <wl_resource_post_error@plt> @ imm = #-0xdf1c
   1a4e4:      	add	sp, sp, #8
   1a4e8:      	pop	{r4, r5, r6, pc}
   1a4ec:      	mov	r0, r6
   1a4f0:      	mov	r2, #1
   1a4f4:      	add	sp, sp, #8
   1a4f8:      	pop	{r4, r5, r6, lr}
   1a4fc:      	b	0x1a264 <wlxs_shell_install_plugin+0xfb8> @ imm = #-0x2a0
   1a500:      	ldr	r6, [pc, #0x44]         @ 0x1a54c <wlxs_shell_install_plugin+0x12a0>
   1a504:      	movw	r2, #0x478
   1a508:      	ldr	r3, [pc, #0x40]         @ 0x1a550 <wlxs_shell_install_plugin+0x12a4>
   1a50c:      	ldr	r5, [pc, #0x40]         @ 0x1a554 <wlxs_shell_install_plugin+0x12a8>
   1a510:      	add	r12, pc, r6
   1a514:      	add	r0, pc, r3
   1a518:      	add	r3, r12, #108
   1a51c:      	add	r1, pc, r5
   1a520:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xde60
   1a524:      	ldr	r0, [pc, #0x2c]         @ 0x1a558 <wlxs_shell_install_plugin+0x12ac>
   1a528:      	movw	r2, #0x479
   1a52c:      	ldr	lr, [pc, #0x28]         @ 0x1a55c <wlxs_shell_install_plugin+0x12b0>
   1a530:      	ldr	r4, [pc, #0x28]         @ 0x1a560 <wlxs_shell_install_plugin+0x12b4>
   1a534:      	add	r1, pc, r0
   1a538:      	add	r3, r1, #108
   1a53c:      	add	r0, pc, lr
   1a540:      	add	r1, pc, r4
   1a544:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xde84
   1a548:      	andeq	r7, r0, r12, asr #25
   1a54c:      	andeq	r7, r0, r0, ror #18
   1a550:      	andeq	r7, r0, r12, ror lr
   1a554:      	andeq	r7, r0, r8, ror #22
   1a558:      	andeq	r7, r0, r12, lsr r9
   1a55c:      	andeq	r7, r0, r0, ror #24
   1a560:      	andeq	r7, r0, r4, asr #22
   1a564:      	push	{r3, r4, r5, r6, r7, lr}
   1a568:      	mov	r0, r1
   1a56c:      	mov	r5, r2
   1a570:      	mov	r7, r3
   1a574:      	ldr	r6, [sp, #0x18]
   1a578:      	bl	0xc674 <wl_resource_get_user_data@plt> @ imm = #-0xdf0c
   1a57c:      	mov	r1, #0
   1a580:      	mov	r4, r0
   1a584:      	add	r0, r0, #80
   1a588:      	bl	0x19844 <wlxs_shell_install_plugin+0x598> @ imm = #-0xd4c
   1a58c:      	cmp	r5, #0
   1a590:      	beq	0x1a5a0 <wlxs_shell_install_plugin+0x12f4> @ imm = #0x8
   1a594:      	mov	r0, r5
   1a598:      	add	r1, r4, #88
   1a59c:      	bl	0xc800 <wl_resource_add_destroy_listener@plt> @ imm = #-0xdda4
   1a5a0:      	ldr	r3, [r4, #0x94]
   1a5a4:      	str	r5, [r4, #0x64]
   1a5a8:      	orr	r0, r3, #1
   1a5ac:      	str	r7, [r4, #0x50]
   1a5b0:      	str	r6, [r4, #0x54]
   1a5b4:      	str	r0, [r4, #0x94]
   1a5b8:      	pop	{r3, r4, r5, r6, r7, pc}
   1a5bc:      	push	{r3, r4, r5, r6, r7, lr}
   1a5c0:      	subs	r5, r1, #0
   1a5c4:      	mov	r4, r0
   1a5c8:      	beq	0x1a650 <wlxs_shell_install_plugin+0x13a4> @ imm = #0x80
   1a5cc:      	ldr	r3, [r0, #0x8]
   1a5d0:      	cmp	r3, #0
   1a5d4:      	bne	0x1a650 <wlxs_shell_install_plugin+0x13a4> @ imm = #0x74
   1a5d8:      	ldr	r0, [r0, #0x88]
   1a5dc:      	cmp	r0, #0
   1a5e0:      	bne	0x1a6ac <wlxs_shell_install_plugin+0x1400> @ imm = #0xc4
   1a5e4:      	ldr	r1, [r4, #0x14]
   1a5e8:      	cmp	r1, #0
   1a5ec:      	beq	0x1a5fc <wlxs_shell_install_plugin+0x1350> @ imm = #0x8
   1a5f0:      	ldr	r2, [r4, #0xd0]
   1a5f4:      	cmp	r2, #0
   1a5f8:      	bne	0x1a6d0 <wlxs_shell_install_plugin+0x1424> @ imm = #0xd0
   1a5fc:      	add	r6, r4, #8
   1a600:      	mov	r1, #4
   1a604:      	mov	r0, r6
   1a608:      	bl	0xc77c <wl_array_add@plt> @ imm = #-0xde94
   1a60c:      	subs	r12, r0, #0
   1a610:      	beq	0x1a6a4 <wlxs_shell_install_plugin+0x13f8> @ imm = #0x8c
   1a614:      	mov	r7, #0
   1a618:      	add	r0, r4, #136
   1a61c:      	str	r7, [r12]
   1a620:      	mov	r1, #4
   1a624:      	bl	0xc77c <wl_array_add@plt> @ imm = #-0xdeb0
   1a628:      	cmp	r0, #0
   1a62c:      	beq	0x1a6a4 <wlxs_shell_install_plugin+0x13f8> @ imm = #0x70
   1a630:      	str	r7, [r0]
   1a634:      	mov	r1, #4
   1a638:      	add	r0, r4, #208
   1a63c:      	bl	0xc77c <wl_array_add@plt> @ imm = #-0xdec8
   1a640:      	cmp	r0, #0
   1a644:      	beq	0x1a6a4 <wlxs_shell_install_plugin+0x13f8> @ imm = #0x58
   1a648:      	str	r7, [r0]
   1a64c:      	b	0x1a654 <wlxs_shell_install_plugin+0x13a8> @ imm = #0x0
   1a650:      	add	r6, r4, #8
   1a654:      	mov	r0, r6
   1a658:      	mov	r1, #4
   1a65c:      	bl	0xc77c <wl_array_add@plt> @ imm = #-0xdee8
   1a660:      	cmp	r0, #0
   1a664:      	beq	0x1a6a4 <wlxs_shell_install_plugin+0x13f8> @ imm = #0x38
   1a668:      	str	r5, [r0]
   1a66c:      	mov	r1, #4
   1a670:      	add	r0, r4, #136
   1a674:      	bl	0xc77c <wl_array_add@plt> @ imm = #-0xdf00
   1a678:      	cmp	r0, #0
   1a67c:      	beq	0x1a6a4 <wlxs_shell_install_plugin+0x13f8> @ imm = #0x20
   1a680:      	str	r5, [r0]
   1a684:      	mov	r1, #4
   1a688:      	add	r0, r4, #208
   1a68c:      	bl	0xc77c <wl_array_add@plt> @ imm = #-0xdf18
   1a690:      	cmp	r0, #0
   1a694:      	beq	0x1a6a4 <wlxs_shell_install_plugin+0x13f8> @ imm = #0x8
   1a698:      	str	r5, [r0]
   1a69c:      	mov	r0, #1
   1a6a0:      	pop	{r3, r4, r5, r6, r7, pc}
   1a6a4:      	mov	r0, #0
   1a6a8:      	pop	{r3, r4, r5, r6, r7, pc}
   1a6ac:      	ldr	lr, [pc, #0x40]         @ 0x1a6f4 <wlxs_shell_install_plugin+0x1448>
   1a6b0:      	movw	r2, #0x4e9
   1a6b4:      	ldr	r0, [pc, #0x3c]         @ 0x1a6f8 <wlxs_shell_install_plugin+0x144c>
   1a6b8:      	ldr	r1, [pc, #0x3c]         @ 0x1a6fc <wlxs_shell_install_plugin+0x1450>
   1a6bc:      	add	r3, pc, lr
   1a6c0:      	add	r0, pc, r0
   1a6c4:      	add	r3, r3, #132
   1a6c8:      	add	r1, pc, r1
   1a6cc:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xe00c
   1a6d0:      	ldr	r4, [pc, #0x28]         @ 0x1a700 <wlxs_shell_install_plugin+0x1454>
   1a6d4:      	movw	r2, #0x4ea
   1a6d8:      	ldr	r6, [pc, #0x24]         @ 0x1a704 <wlxs_shell_install_plugin+0x1458>
   1a6dc:      	ldr	r7, [pc, #0x24]         @ 0x1a708 <wlxs_shell_install_plugin+0x145c>
   1a6e0:      	add	r5, pc, r4
   1a6e4:      	add	r0, pc, r6
   1a6e8:      	add	r3, r5, #132
   1a6ec:      	add	r1, pc, r7
   1a6f0:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xe030
   1a6f4:      	strheq	r7, [r0], -r4
   1a6f8:      	andeq	r7, r0, r8, lsl r11
   1a6fc:      	strheq	r7, [r0], -r12
   1a700:      	muleq	r0, r0, r7
   1a704:      	andeq	r7, r0, r0, lsr #22
   1a708:      	muleq	r0, r8, r9

0001a70c <wlxs_surface_get_primary_view>:
   1a70c:      	push	{r4, lr}
   1a710:      	subs	r4, r0, #0
   1a714:      	beq	0x1a75c <wlxs_surface_get_primary_view+0x50> @ imm = #0x40
   1a718:      	add	r0, r4, #24
   1a71c:      	bl	0xc92c <wl_list_empty@plt> @ imm = #-0xddf8
   1a720:      	cmp	r0, #0
   1a724:      	bne	0x1a73c <wlxs_surface_get_primary_view+0x30> @ imm = #0x10
   1a728:      	ldr	r0, [r4, #0x1c]
   1a72c:      	cmp	r0, #0
   1a730:      	beq	0x1a744 <wlxs_surface_get_primary_view+0x38> @ imm = #0xc
   1a734:      	sub	r0, r0, #4
   1a738:      	pop	{r4, pc}
   1a73c:      	mov	r0, #0
   1a740:      	pop	{r4, pc}
   1a744:      	ldr	r1, [pc, #0x34]         @ 0x1a780 <wlxs_surface_get_primary_view+0x74>
   1a748:      	mov	r2, #52
   1a74c:      	ldr	r3, [pc, #0x30]         @ 0x1a784 <wlxs_surface_get_primary_view+0x78>
   1a750:      	add	r0, pc, r1
   1a754:      	add	r1, pc, r3
   1a758:      	bl	0x1ea54 <npe_abort>     @ imm = #0x42f4
   1a75c:      	ldr	r2, [pc, #0x24]         @ 0x1a788 <wlxs_surface_get_primary_view+0x7c>
   1a760:      	ldr	r12, [pc, #0x24]        @ 0x1a78c <wlxs_surface_get_primary_view+0x80>
   1a764:      	ldr	lr, [pc, #0x24]         @ 0x1a790 <wlxs_surface_get_primary_view+0x84>
   1a768:      	add	r4, pc, r2
   1a76c:      	add	r0, pc, r12
   1a770:      	mov	r2, #47
   1a774:      	add	r3, r4, #152
   1a778:      	add	r1, pc, lr
   1a77c:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xe0bc
   1a780:      	andeq	r7, r0, r4, lsl #22
   1a784:      	andeq	r7, r0, r0, lsr r9
   1a788:      	andeq	r7, r0, r8, lsl #14
   1a78c:      	andeq	r6, r0, r0, asr r8
   1a790:      	andeq	r7, r0, r12, lsl #18

0001a794 <wlxs_surface_damage>:
   1a794:      	subs	r2, r0, #0
   1a798:      	str	lr, [sp, #-0x4]!
   1a79c:      	sub	sp, sp, #12
   1a7a0:      	beq	0x1a7c4 <wlxs_surface_damage+0x30> @ imm = #0x1c
   1a7a4:      	ldr	r12, [r2, #0x24]
   1a7a8:      	mov	r1, #0
   1a7ac:      	ldr	r3, [r2, #0x20]
   1a7b0:      	mov	r2, r1
   1a7b4:      	str	r12, [sp]
   1a7b8:      	bl	0x19d8c <wlxs_shell_install_plugin+0xae0> @ imm = #-0xa34
   1a7bc:      	add	sp, sp, #12
   1a7c0:      	ldr	pc, [sp], #4
   1a7c4:      	ldr	r3, [pc, #0x1c]         @ 0x1a7e8 <wlxs_surface_damage+0x54>
   1a7c8:      	mov	r2, #252
   1a7cc:      	ldr	r0, [pc, #0x18]         @ 0x1a7ec <wlxs_surface_damage+0x58>
   1a7d0:      	ldr	lr, [pc, #0x18]         @ 0x1a7f0 <wlxs_surface_damage+0x5c>
   1a7d4:      	add	r1, pc, r3
   1a7d8:      	add	r3, r1, #184
   1a7dc:      	add	r0, pc, r0
   1a7e0:      	add	r1, pc, lr
   1a7e4:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xe124
   1a7e8:      	muleq	r0, r12, r6
   1a7ec:      	andeq	r6, r0, r0, ror #15
   1a7f0:      	andeq	r7, r0, r4, lsr #17
   1a7f4:      	ldr	r12, [r0]
   1a7f8:      	push	{r3, r4, r5, r6, r7, lr}
   1a7fc:      	lsrs	r3, r12, #2
   1a800:      	mov	r7, r0
   1a804:      	mov	r6, r1
   1a808:      	popeq	{r3, r4, r5, r6, r7, pc}
   1a80c:      	mov	r3, #0
   1a810:      	mov	r4, r3
   1a814:      	ldr	r2, [r6]
   1a818:      	ldr	r5, [r2, r3, lsl #2]
   1a81c:      	cmp	r5, #0
   1a820:      	beq	0x1a840 <wlxs_surface_damage+0xac> @ imm = #0x18
   1a824:      	ldr	r0, [r5, #0xc]
   1a828:      	bl	0x1a794 <wlxs_surface_damage> @ imm = #-0x9c
   1a82c:      	ldr	r1, [r5, #0xc]
   1a830:      	add	r0, r1, #8
   1a834:      	add	r1, r1, #16
   1a838:      	bl	0x1a7f4 <wlxs_surface_damage+0x60> @ imm = #-0x4c
   1a83c:      	ldr	r12, [r7]
   1a840:      	add	r4, r4, #1
   1a844:      	cmp	r4, r12, lsr #2
   1a848:      	mov	r3, r4
   1a84c:      	blo	0x1a814 <wlxs_surface_damage+0x80> @ imm = #-0x40
   1a850:      	pop	{r3, r4, r5, r6, r7, pc}
   1a854:      	push	{r4, r5, r6, r7, r8, r9, r10, lr}
   1a858:      	mov	r7, r0
   1a85c:      	ldr	r0, [r0]
   1a860:      	mov	r10, r1
   1a864:      	mov	r8, r2
   1a868:      	lsrs	r3, r0, #2
   1a86c:      	popeq	{r4, r5, r6, r7, r8, r9, r10, pc}
   1a870:      	mov	r3, #0
   1a874:      	mov	r9, #1
   1a878:      	mov	r6, r3
   1a87c:      	b	0x1a8f0 <wlxs_surface_damage+0x15c> @ imm = #0x6c
   1a880:      	cmp	r8, #0
   1a884:      	addeq	r2, r4, #20
   1a888:      	addeq	r3, r4, #28
   1a88c:      	ldmeq	r2, {r0, r1}
   1a890:      	stmeq	r3, {r0, r1}
   1a894:      	ldr	r3, [r4]
   1a898:      	ldr	r2, [r4, #0x1c]
   1a89c:      	cmp	r2, r3
   1a8a0:      	bne	0x1a8b4 <wlxs_surface_damage+0x120> @ imm = #0xc
   1a8a4:      	ldr	r2, [r4, #0x20]
   1a8a8:      	ldr	r0, [r4, #0x4]
   1a8ac:      	cmp	r2, r0
   1a8b0:      	beq	0x1a8dc <wlxs_surface_damage+0x148> @ imm = #0x24
   1a8b4:      	mov	r0, r5
   1a8b8:      	bl	0x1a794 <wlxs_surface_damage> @ imm = #-0x12c
   1a8bc:      	ldr	r2, [r4, #0x1c]
   1a8c0:      	ldr	r3, [r4, #0x20]
   1a8c4:      	mov	r0, r5
   1a8c8:      	stm	r4, {r2, r3}
   1a8cc:      	strb	r9, [r5, #0xec]
   1a8d0:      	bl	0x1a794 <wlxs_surface_damage> @ imm = #-0x144
   1a8d4:      	mov	r0, r5
   1a8d8:      	bl	0x1a014 <wlxs_shell_install_plugin+0xd68> @ imm = #-0x8cc
   1a8dc:      	ldr	r0, [r7]
   1a8e0:      	add	r6, r6, #1
   1a8e4:      	cmp	r6, r0, lsr #2
   1a8e8:      	mov	r3, r6
   1a8ec:      	pophs	{r4, r5, r6, r7, r8, r9, r10, pc}
   1a8f0:      	ldr	r12, [r10]
   1a8f4:      	ldr	r4, [r12, r3, lsl #2]
   1a8f8:      	cmp	r4, #0
   1a8fc:      	beq	0x1a8e0 <wlxs_surface_damage+0x14c> @ imm = #-0x24
   1a900:      	ldr	r5, [r4, #0xc]
   1a904:      	cmp	r5, #0
   1a908:      	bne	0x1a880 <wlxs_surface_damage+0xec> @ imm = #-0x90
   1a90c:      	ldr	r1, [pc, #0x1c]         @ 0x1a930 <wlxs_surface_damage+0x19c>
   1a910:      	movw	r2, #0x2e6
   1a914:      	ldr	r5, [pc, #0x18]         @ 0x1a934 <wlxs_surface_damage+0x1a0>
   1a918:      	ldr	r6, [pc, #0x18]         @ 0x1a938 <wlxs_surface_damage+0x1a4>
   1a91c:      	add	r4, pc, r1
   1a920:      	add	r0, pc, r5
   1a924:      	add	r3, r4, #204
   1a928:      	add	r1, pc, r6
   1a92c:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xe26c
   1a930:      	andeq	r7, r0, r4, asr r5
   1a934:      	muleq	r0, r12, r6
   1a938:      	andeq	r7, r0, r12, asr r7
   1a93c:      	push	{r4, r5, r6, r7, r8, lr}
   1a940:      	subs	r5, r0, #0
   1a944:      	beq	0x1aa24 <wlxs_surface_damage+0x290> @ imm = #0xd8
   1a948:      	ldr	r4, [r5, #0x14]
   1a94c:      	cmp	r4, #0
   1a950:      	popeq	{r4, r5, r6, r7, r8, pc}
   1a954:      	bl	0x1a794 <wlxs_surface_damage> @ imm = #-0x1c8
   1a958:      	add	r1, r5, #16
   1a95c:      	add	r0, r5, #8
   1a960:      	bl	0x1a7f4 <wlxs_surface_damage+0x60> @ imm = #-0x174
   1a964:      	mov	r0, r5
   1a968:      	bl	0x1a014 <wlxs_shell_install_plugin+0xd68> @ imm = #-0x95c
   1a96c:      	add	r0, r5, #152
   1a970:      	mov	r1, #1
   1a974:      	bl	0x19be8 <wlxs_shell_install_plugin+0x93c> @ imm = #-0xd94
   1a978:      	ldr	r6, [r4, #0x8]
   1a97c:      	cmp	r6, #0
   1a980:      	beq	0x1a9fc <wlxs_surface_damage+0x268> @ imm = #0x74
   1a984:      	add	r8, r6, #8
   1a988:      	mov	r1, r4
   1a98c:      	mov	r0, r8
   1a990:      	bl	0x1d7e0 <wlxs_array_contains_ptr> @ imm = #0x2e48
   1a994:      	cmp	r0, #0
   1a998:      	beq	0x1aa90 <wlxs_surface_damage+0x2fc> @ imm = #0xf0
   1a99c:      	add	r7, r6, #136
   1a9a0:      	mov	r0, r8
   1a9a4:      	mov	r1, r4
   1a9a8:      	bl	0x1d750 <wlxs_array_remove_ptr> @ imm = #0x2da0
   1a9ac:      	mov	r0, r7
   1a9b0:      	mov	r1, r4
   1a9b4:      	bl	0x1d7e0 <wlxs_array_contains_ptr> @ imm = #0x2e24
   1a9b8:      	cmp	r0, #0
   1a9bc:      	beq	0x1aa6c <wlxs_surface_damage+0x2d8> @ imm = #0xa8
   1a9c0:      	mov	r0, r7
   1a9c4:      	mov	r1, r4
   1a9c8:      	bl	0x1d750 <wlxs_array_remove_ptr> @ imm = #0x2d80
   1a9cc:      	ldr	r12, [r6, #0x14]
   1a9d0:      	cmp	r12, #0
   1a9d4:      	beq	0x1a9fc <wlxs_surface_damage+0x268> @ imm = #0x20
   1a9d8:      	add	r6, r6, #208
   1a9dc:      	mov	r1, r4
   1a9e0:      	mov	r0, r6
   1a9e4:      	bl	0x1d7e0 <wlxs_array_contains_ptr> @ imm = #0x2df4
   1a9e8:      	cmp	r0, #0
   1a9ec:      	beq	0x1aab4 <wlxs_surface_damage+0x320> @ imm = #0xc0
   1a9f0:      	mov	r0, r6
   1a9f4:      	mov	r1, r4
   1a9f8:      	bl	0x1d750 <wlxs_array_remove_ptr> @ imm = #0x2d50
   1a9fc:      	ldr	r0, [r4, #0x10]
   1aa00:      	cmp	r0, #0
   1aa04:      	beq	0x1aa48 <wlxs_surface_damage+0x2b4> @ imm = #0x3c
   1aa08:      	mov	r1, #0
   1aa0c:      	bl	0xca94 <wl_resource_set_user_data@plt> @ imm = #-0xdf80
   1aa10:      	mov	r0, r4
   1aa14:      	bl	0xc728 <free@plt>       @ imm = #-0xe2f4
   1aa18:      	mov	r0, #0
   1aa1c:      	str	r0, [r5, #0x14]
   1aa20:      	pop	{r4, r5, r6, r7, r8, pc}
   1aa24:      	ldr	r2, [pc, #0xac]         @ 0x1aad8 <wlxs_surface_damage+0x344>
   1aa28:      	ldr	r8, [pc, #0xac]         @ 0x1aadc <wlxs_surface_damage+0x348>
   1aa2c:      	ldr	lr, [pc, #0xac]         @ 0x1aae0 <wlxs_surface_damage+0x34c>
   1aa30:      	add	r12, pc, r2
   1aa34:      	add	r0, pc, r8
   1aa38:      	movw	r2, #0x3ea
   1aa3c:      	add	r3, r12, #240
   1aa40:      	add	r1, pc, lr
   1aa44:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xe384
   1aa48:      	ldr	r4, [pc, #0x94]         @ 0x1aae4 <wlxs_surface_damage+0x350>
   1aa4c:      	movw	r2, #0x40a
   1aa50:      	ldr	r6, [pc, #0x90]         @ 0x1aae8 <wlxs_surface_damage+0x354>
   1aa54:      	ldr	r7, [pc, #0x90]         @ 0x1aaec <wlxs_surface_damage+0x358>
   1aa58:      	add	r5, pc, r4
   1aa5c:      	add	r0, pc, r6
   1aa60:      	add	r3, r5, #240
   1aa64:      	add	r1, pc, r7
   1aa68:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xe3a8
   1aa6c:      	ldr	r2, [pc, #0x7c]         @ 0x1aaf0 <wlxs_surface_damage+0x35c>
   1aa70:      	ldr	r6, [pc, #0x7c]         @ 0x1aaf4 <wlxs_surface_damage+0x360>
   1aa74:      	ldr	r7, [pc, #0x7c]         @ 0x1aaf8 <wlxs_surface_damage+0x364>
   1aa78:      	add	r5, pc, r2
   1aa7c:      	add	r0, pc, r6
   1aa80:      	movw	r2, #0x3ff
   1aa84:      	add	r3, r5, #240
   1aa88:      	add	r1, pc, r7
   1aa8c:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xe3cc
   1aa90:      	ldr	r3, [pc, #0x64]         @ 0x1aafc <wlxs_surface_damage+0x368>
   1aa94:      	movw	r2, #0x3fb
   1aa98:      	ldr	r0, [pc, #0x60]         @ 0x1ab00 <wlxs_surface_damage+0x36c>
   1aa9c:      	ldr	r4, [pc, #0x60]         @ 0x1ab04 <wlxs_surface_damage+0x370>
   1aaa0:      	add	r1, pc, r3
   1aaa4:      	add	r3, r1, #240
   1aaa8:      	add	r0, pc, r0
   1aaac:      	add	r1, pc, r4
   1aab0:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xe3f0
   1aab4:      	ldr	r8, [pc, #0x4c]         @ 0x1ab08 <wlxs_surface_damage+0x374>
   1aab8:      	movw	r2, #0x405
   1aabc:      	ldr	r3, [pc, #0x48]         @ 0x1ab0c <wlxs_surface_damage+0x378>
   1aac0:      	ldr	r1, [pc, #0x48]         @ 0x1ab10 <wlxs_surface_damage+0x37c>
   1aac4:      	add	lr, pc, r8
   1aac8:      	add	r0, pc, r3
   1aacc:      	add	r3, lr, #240
   1aad0:      	add	r1, pc, r1
   1aad4:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xe414
   1aad8:      	andeq	r7, r0, r0, asr #8
   1aadc:      	andeq	r6, r0, r8, lsl #11
   1aae0:      	andeq	r7, r0, r4, asr #12
   1aae4:      	andeq	r7, r0, r8, lsl r4
   1aae8:      	ldrdeq	r7, r8, [r0], -r0
   1aaec:      	andeq	r7, r0, r0, lsr #12
   1aaf0:      	strdeq	r7, r8, [r0], -r8
   1aaf4:      	andeq	r7, r0, r4, lsr #16
   1aaf8:      	strdeq	r7, r8, [r0], -r12
   1aafc:      	ldrdeq	r7, r8, [r0], -r0
   1ab00:      	andeq	r7, r0, r0, asr #15
   1ab04:      	ldrdeq	r7, r8, [r0], -r8
   1ab08:      	andeq	r7, r0, r12, lsr #7
   1ab0c:      	andeq	r7, r0, r0, lsr #16
   1ab10:      	strheq	r7, [r0], -r4
   1ab14:      	push	{r3, lr}
   1ab18:      	bl	0xc674 <wl_resource_get_user_data@plt> @ imm = #-0xe4ac
   1ab1c:      	cmp	r0, #0
   1ab20:      	popeq	{r3, pc}
   1ab24:      	ldr	r0, [r0, #0xc]
   1ab28:      	pop	{r3, lr}
   1ab2c:      	b	0x1a93c <wlxs_surface_damage+0x1a8> @ imm = #-0x1f8

0001ab30 <wlxs_surface_set_alpha_picking_threshold>:
   1ab30:      	push	{r4, r5, r6, lr}
   1ab34:      	subs	r5, r0, #0
   1ab38:      	mov	r6, r1
   1ab3c:      	beq	0x1ab98 <wlxs_surface_set_alpha_picking_threshold+0x68> @ imm = #0x54
   1ab40:      	ldr	r3, [r5, #0xe0]
   1ab44:      	cmp	r3, r1
   1ab48:      	popeq	{r4, r5, r6, pc}
   1ab4c:      	ldr	r0, [r5, #0x8]
   1ab50:      	lsrs	r3, r0, #2
   1ab54:      	beq	0x1ab90 <wlxs_surface_set_alpha_picking_threshold+0x60> @ imm = #0x34
   1ab58:      	mov	r12, #0
   1ab5c:      	mov	r4, r12
   1ab60:      	ldr	r2, [r5, #0x10]
   1ab64:      	ldr	r1, [r2, r12, lsl #2]
   1ab68:      	cmp	r1, #0
   1ab6c:      	beq	0x1ab80 <wlxs_surface_set_alpha_picking_threshold+0x50> @ imm = #0xc
   1ab70:      	ldr	r0, [r1, #0xc]
   1ab74:      	mov	r1, r6
   1ab78:      	bl	0x1ab30 <wlxs_surface_set_alpha_picking_threshold> @ imm = #-0x50
   1ab7c:      	ldr	r0, [r5, #0x8]
   1ab80:      	add	r4, r4, #1
   1ab84:      	cmp	r4, r0, lsr #2
   1ab88:      	mov	r12, r4
   1ab8c:      	blo	0x1ab60 <wlxs_surface_set_alpha_picking_threshold+0x30> @ imm = #-0x34
   1ab90:      	str	r6, [r5, #0xe0]
   1ab94:      	pop	{r4, r5, r6, pc}
   1ab98:      	ldr	r4, [pc, #0x1c]         @ 0x1abbc <wlxs_surface_set_alpha_picking_threshold+0x8c>
   1ab9c:      	mov	r2, #344
   1aba0:      	ldr	r6, [pc, #0x18]         @ 0x1abc0 <wlxs_surface_set_alpha_picking_threshold+0x90>
   1aba4:      	ldr	lr, [pc, #0x18]         @ 0x1abc4 <wlxs_surface_set_alpha_picking_threshold+0x94>
   1aba8:      	add	r5, pc, r4
   1abac:      	add	r0, pc, r6
   1abb0:      	add	r3, r5, #268
   1abb4:      	add	r1, pc, lr
   1abb8:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xe4f8
   1abbc:      	andeq	r7, r0, r8, asr #5
   1abc0:      	andeq	r6, r0, r0, lsl r4
   1abc4:      	ldrdeq	r7, r8, [r0], -r0
   1abc8:      	push	{r3, r4, r5, r6, r7, lr}
   1abcc:      	subs	r7, r1, #0
   1abd0:      	beq	0x1ac60 <wlxs_surface_set_alpha_picking_threshold+0x130> @ imm = #0x88
   1abd4:      	cmp	r0, #0
   1abd8:      	beq	0x1ac3c <wlxs_surface_set_alpha_picking_threshold+0x10c> @ imm = #0x5c
   1abdc:      	cmp	r0, r7
   1abe0:      	popeq	{r3, r4, r5, r6, r7, pc}
   1abe4:      	ldr	r6, [r0, #0x8]
   1abe8:      	lsrs	r6, r6, #2
   1abec:      	beq	0x1ac34 <wlxs_surface_set_alpha_picking_threshold+0x104> @ imm = #0x40
   1abf0:      	ldr	r5, [r0, #0x10]
   1abf4:      	mov	r1, #0
   1abf8:      	mov	r4, r1
   1abfc:      	ldr	r3, [r5, r1, lsl #2]
   1ac00:      	cmp	r3, #0
   1ac04:      	beq	0x1ac1c <wlxs_surface_set_alpha_picking_threshold+0xec> @ imm = #0x10
   1ac08:      	ldr	r0, [r3, #0xc]
   1ac0c:      	mov	r1, r7
   1ac10:      	bl	0x1abc8 <wlxs_surface_set_alpha_picking_threshold+0x98> @ imm = #-0x50
   1ac14:      	cmp	r0, #0
   1ac18:      	popne	{r3, r4, r5, r6, r7, pc}
   1ac1c:      	add	r4, r4, #1
   1ac20:      	cmp	r4, r6
   1ac24:      	mov	r1, r4
   1ac28:      	bne	0x1abfc <wlxs_surface_set_alpha_picking_threshold+0xcc> @ imm = #-0x34
   1ac2c:      	mov	r0, #0
   1ac30:      	pop	{r3, r4, r5, r6, r7, pc}
   1ac34:      	mov	r0, r6
   1ac38:      	pop	{r3, r4, r5, r6, r7, pc}
   1ac3c:      	ldr	r0, [pc, #0x40]         @ 0x1ac84 <wlxs_surface_set_alpha_picking_threshold+0x154>
   1ac40:      	movw	r2, #0x16d
   1ac44:      	ldr	r5, [pc, #0x3c]         @ 0x1ac88 <wlxs_surface_set_alpha_picking_threshold+0x158>
   1ac48:      	ldr	r7, [pc, #0x3c]         @ 0x1ac8c <wlxs_surface_set_alpha_picking_threshold+0x15c>
   1ac4c:      	add	r4, pc, r0
   1ac50:      	add	r3, r4, #312
   1ac54:      	add	r0, pc, r5
   1ac58:      	add	r1, pc, r7
   1ac5c:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xe59c
   1ac60:      	ldr	r2, [pc, #0x28]         @ 0x1ac90 <wlxs_surface_set_alpha_picking_threshold+0x160>
   1ac64:      	ldr	lr, [pc, #0x28]         @ 0x1ac94 <wlxs_surface_set_alpha_picking_threshold+0x164>
   1ac68:      	ldr	r6, [pc, #0x28]         @ 0x1ac98 <wlxs_surface_set_alpha_picking_threshold+0x168>
   1ac6c:      	add	r12, pc, r2
   1ac70:      	add	r0, pc, lr
   1ac74:      	mov	r2, #364
   1ac78:      	add	r3, r12, #312
   1ac7c:      	add	r1, pc, r6
   1ac80:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xe5c0
   1ac84:      	andeq	r7, r0, r4, lsr #4
   1ac88:      	strdeq	r7, r8, [r0], -r0
   1ac8c:      	andeq	r7, r0, r12, lsr #8
   1ac90:      	andeq	r7, r0, r4, lsl #4
   1ac94:      	andeq	r6, r0, r12, asr #6
   1ac98:      	andeq	r7, r0, r8, lsl #8
   1ac9c:      	mov	r1, #0
   1aca0:      	b	0x19470 <wlxs_shell_install_plugin+0x1c4> @ imm = #-0x1838
   1aca4:      	push	{r3, r4, r5, r6, r7, lr}
   1aca8:      	mov	r4, r0
   1acac:      	ldr	r0, [r0, #0x28]
   1acb0:      	mov	r5, r1
   1acb4:      	cmp	r0, r1
   1acb8:      	popeq	{r3, r4, r5, r6, r7, pc}
   1acbc:      	adds	r6, r1, #0
   1acc0:      	movne	r6, #1
   1acc4:      	adds	r7, r0, #0
   1acc8:      	eor	r3, r6, #1
   1accc:      	movne	r7, #1
   1acd0:      	tst	r7, r3
   1acd4:      	bne	0x1ad38 <wlxs_surface_set_alpha_picking_threshold+0x208> @ imm = #0x5c
   1acd8:      	cmp	r0, #0
   1acdc:      	beq	0x1acf4 <wlxs_surface_set_alpha_picking_threshold+0x1c4> @ imm = #0x10
   1ace0:      	bl	0x14bc0 <wlxs_buffer_unref> @ imm = #-0x6128
   1ace4:      	mov	r0, #0
   1ace8:      	str	r0, [r4, #0x28]
   1acec:      	str	r0, [r4, #0x20]
   1acf0:      	str	r0, [r4, #0x24]
   1acf4:      	cmp	r6, #0
   1acf8:      	popeq	{r3, r4, r5, r6, r7, pc}
   1acfc:      	mov	r0, r5
   1ad00:      	bl	0x1424c <wlxs_buffer_ref> @ imm = #-0x6abc
   1ad04:      	str	r0, [r4, #0x28]
   1ad08:      	mov	r0, r5
   1ad0c:      	bl	0x14c30 <wlxs_buffer_width> @ imm = #-0x60e4
   1ad10:      	str	r0, [r4, #0x20]
   1ad14:      	mov	r0, r5
   1ad18:      	bl	0x14cf0 <wlxs_buffer_height> @ imm = #-0x6030
   1ad1c:      	cmp	r7, #0
   1ad20:      	str	r0, [r4, #0x24]
   1ad24:      	popne	{r3, r4, r5, r6, r7, pc}
   1ad28:      	add	r0, r4, #8
   1ad2c:      	add	r1, r4, #16
   1ad30:      	pop	{r3, r4, r5, r6, r7, lr}
   1ad34:      	b	0x1a7f4 <wlxs_surface_damage+0x60> @ imm = #-0x548
   1ad38:      	add	r0, r4, #8
   1ad3c:      	add	r1, r4, #16
   1ad40:      	bl	0x1a7f4 <wlxs_surface_damage+0x60> @ imm = #-0x554
   1ad44:      	ldr	r0, [r4, #0x28]
   1ad48:      	b	0x1acd8 <wlxs_surface_set_alpha_picking_threshold+0x1a8> @ imm = #-0x78
   1ad4c:      	ldr	r3, [r1, #0x44]
   1ad50:      	push	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
   1ad54:      	tst	r3, #1
   1ad58:      	sub	sp, sp, #108
   1ad5c:      	mov	r6, r1
   1ad60:      	mov	r5, r0
   1ad64:      	beq	0x1af64 <wlxs_surface_set_alpha_picking_threshold+0x434> @ imm = #0x1f8
   1ad68:      	ldr	r1, [r1, #0x14]
   1ad6c:      	ldr	r12, [r6]
   1ad70:      	ldr	r2, [r6, #0x4]
   1ad74:      	ldr	r4, [r5, #0x20]
   1ad78:      	ldr	r10, [r5, #0x24]
   1ad7c:      	ldr	r0, [r0, #0x4]
   1ad80:      	str	r1, [sp, #0x18]
   1ad84:      	str	r12, [sp, #0x10]
   1ad88:      	str	r2, [sp, #0x14]
   1ad8c:      	str	r4, [sp, #0x1c]
   1ad90:      	str	r10, [sp, #0x28]
   1ad94:      	bl	0xe554 <_start+0x1638>  @ imm = #-0xc848
   1ad98:      	cmp	r0, #0
   1ad9c:      	str	r0, [sp, #0x24]
   1ada0:      	beq	0x1b1f8 <wlxs_surface_set_alpha_picking_threshold+0x6c8> @ imm = #0x450
   1ada4:      	ldr	r0, [r5, #0x28]
   1ada8:      	cmp	r0, #0
   1adac:      	streq	r0, [sp, #0x2c]
   1adb0:      	beq	0x1adc4 <wlxs_surface_set_alpha_picking_threshold+0x294> @ imm = #0xc
   1adb4:      	bl	0x14e70 <wlxs_buffer_has_alpha> @ imm = #-0x5f4c
   1adb8:      	rsbs	r0, r0, #1
   1adbc:      	movlo	r0, #0
   1adc0:      	str	r0, [sp, #0x2c]
   1adc4:      	ldr	r11, [sp, #0x18]
   1adc8:      	cmp	r11, #0
   1adcc:      	beq	0x1b218 <wlxs_surface_set_alpha_picking_threshold+0x6e8> @ imm = #0x444
   1add0:      	ldr	lr, [sp, #0x14]
   1add4:      	ldr	r4, [sp, #0x10]
   1add8:      	orrs	r2, lr, r4
   1addc:      	str	r2, [sp, #0x20]
   1ade0:      	bne	0x1afc0 <wlxs_surface_set_alpha_picking_threshold+0x490> @ imm = #0x1d8
   1ade4:      	ldr	r1, [sp, #0x18]
   1ade8:      	ldr	r0, [sp, #0x24]
   1adec:      	bl	0x14790 <wlxs_output_create_buffer+0xac> @ imm = #-0x6664
   1adf0:      	subs	r1, r0, #0
   1adf4:      	beq	0x1af84 <wlxs_surface_set_alpha_picking_threshold+0x454> @ imm = #0x188
   1adf8:      	mov	r0, r5
   1adfc:      	bl	0x1aca4 <wlxs_surface_set_alpha_picking_threshold+0x174> @ imm = #-0x160
   1ae00:      	ldr	r0, [r5, #0x20]
   1ae04:      	ldr	r10, [sp, #0x1c]
   1ae08:      	cmp	r0, r10
   1ae0c:      	movne	r7, #1
   1ae10:      	beq	0x1af98 <wlxs_surface_set_alpha_picking_threshold+0x468> @ imm = #0x180
   1ae14:      	add	r4, sp, #60
   1ae18:      	mov	r0, r4
   1ae1c:      	bl	0x1737c <wlxs_region_init> @ imm = #-0x3aa8
   1ae20:      	ldr	r1, [sp, #0x28]
   1ae24:      	ldr	r11, [sp, #0x10]
   1ae28:      	mov	r0, r4
   1ae2c:      	ldr	r2, [sp, #0x14]
   1ae30:      	str	r1, [sp]
   1ae34:      	rsb	r1, r11, #0
   1ae38:      	ldr	r3, [sp, #0x1c]
   1ae3c:      	rsb	r2, r2, #0
   1ae40:      	bl	0x17e5c <wlxs_region_union> @ imm = #-0x2fec
   1ae44:      	ldr	r10, [r5, #0x24]
   1ae48:      	mov	r1, #0
   1ae4c:      	ldr	r3, [r5, #0x20]
   1ae50:      	mov	r2, r1
   1ae54:      	mov	r0, r4
   1ae58:      	str	r10, [sp]
   1ae5c:      	bl	0x18230 <wlxs_region_subtract> @ imm = #-0x2c34
   1ae60:      	add	r1, sp, #104
   1ae64:      	mov	r3, #0
   1ae68:      	mov	r0, r4
   1ae6c:      	str	r3, [r1, #-0x30]!
   1ae70:      	bl	0x184bc <wlxs_region_rectangles> @ imm = #-0x29bc
   1ae74:      	ldr	r12, [sp, #0x38]
   1ae78:      	cmp	r12, #0
   1ae7c:      	addgt	r8, r0, #16
   1ae80:      	ble	0x1aeb8 <wlxs_surface_set_alpha_picking_threshold+0x388> @ imm = #0x30
   1ae84:      	ldmdb	r8, {r2, r3, r12}
   1ae88:      	mov	r0, r5
   1ae8c:      	ldr	r1, [r8, #-0x10]
   1ae90:      	add	r8, r8, #16
   1ae94:      	rsb	r3, r1, r3
   1ae98:      	rsb	lr, r2, r12
   1ae9c:      	str	lr, [sp]
   1aea0:      	bl	0x19d8c <wlxs_shell_install_plugin+0xae0> @ imm = #-0x111c
   1aea4:      	ldr	r0, [sp, #0x38]
   1aea8:      	sub	r1, r0, #1
   1aeac:      	str	r1, [sp, #0x38]
   1aeb0:      	cmp	r1, #0
   1aeb4:      	bgt	0x1ae84 <wlxs_surface_set_alpha_picking_threshold+0x354> @ imm = #-0x38
   1aeb8:      	mov	r0, r4
   1aebc:      	bl	0x173c0 <wlxs_region_fini> @ imm = #-0x3b04
   1aec0:      	cmp	r7, #0
   1aec4:      	bne	0x1b188 <wlxs_surface_set_alpha_picking_threshold+0x658> @ imm = #0x2bc
   1aec8:      	ldr	r0, [r5, #0x30]
   1aecc:      	add	r4, r5, #44
   1aed0:      	ldr	r8, [sp, #0x14]
   1aed4:      	ldr	lr, [r5, #0x20]
   1aed8:      	cmp	r4, r0
   1aedc:      	ldr	r1, [r5, #0x24]
   1aee0:      	addne	r9, sp, #72
   1aee4:      	ldr	r12, [sp, #0x10]
   1aee8:      	str	r8, [sp, #0x4c]
   1aeec:      	ldr	r8, [r0, #0x4]
   1aef0:      	str	r12, [sp, #0x48]
   1aef4:      	str	lr, [sp, #0x50]
   1aef8:      	str	r1, [sp, #0x54]
   1aefc:      	bne	0x1af0c <wlxs_surface_set_alpha_picking_threshold+0x3dc> @ imm = #0x8
   1af00:      	b	0x1af24 <wlxs_surface_set_alpha_picking_threshold+0x3f4> @ imm = #0x1c
   1af04:      	mov	r0, r8
   1af08:      	mov	r8, r2
   1af0c:      	ldr	r11, [r0, #0x8]
   1af10:      	mov	r1, r9
   1af14:      	blx	r11
   1af18:      	cmp	r4, r8
   1af1c:      	ldr	r2, [r8, #0x4]
   1af20:      	bne	0x1af04 <wlxs_surface_set_alpha_picking_threshold+0x3d4> @ imm = #-0x24
   1af24:      	mov	r9, #1
   1af28:      	strb	r9, [r5, #0xec]
   1af2c:      	ldr	r0, [r5, #0x28]
   1af30:      	cmp	r0, #0
   1af34:      	beq	0x1af44 <wlxs_surface_set_alpha_picking_threshold+0x414> @ imm = #0x8
   1af38:      	bl	0x14e70 <wlxs_buffer_has_alpha> @ imm = #-0x60d0
   1af3c:      	rsbs	r0, r0, #1
   1af40:      	movlo	r0, #0
   1af44:      	ldr	r10, [sp, #0x20]
   1af48:      	cmp	r10, #0
   1af4c:      	bne	0x1af78 <wlxs_surface_set_alpha_picking_threshold+0x448> @ imm = #0x24
   1af50:      	ldr	r3, [sp, #0x2c]
   1af54:      	eor	r0, r0, r3
   1af58:      	and	r4, r0, #1
   1af5c:      	orrs	r0, r7, r4
   1af60:      	bne	0x1af78 <wlxs_surface_set_alpha_picking_threshold+0x448> @ imm = #0x10
   1af64:      	mov	r0, r6
   1af68:      	mov	r1, #0
   1af6c:      	bl	0x19844 <wlxs_shell_install_plugin+0x598> @ imm = #-0x1730
   1af70:      	add	sp, sp, #108
   1af74:      	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}
   1af78:      	mov	r0, r5
   1af7c:      	bl	0x1a014 <wlxs_shell_install_plugin+0xd68> @ imm = #-0xf70
   1af80:      	b	0x1af64 <wlxs_surface_set_alpha_picking_threshold+0x434> @ imm = #-0x24
   1af84:      	ldr	r0, [r5]
   1af88:      	cmp	r0, #0
   1af8c:      	beq	0x1ae00 <wlxs_surface_set_alpha_picking_threshold+0x2d0> @ imm = #-0x194
   1af90:      	bl	0xc9a4 <wl_resource_post_no_memory@plt> @ imm = #-0xe5f4
   1af94:      	b	0x1ae00 <wlxs_surface_set_alpha_picking_threshold+0x2d0> @ imm = #-0x19c
   1af98:      	ldr	r7, [r5, #0x24]
   1af9c:      	ldr	r12, [sp, #0x28]
   1afa0:      	ldr	lr, [sp, #0x20]
   1afa4:      	subs	r7, r12, r7
   1afa8:      	movne	r7, #1
   1afac:      	cmp	lr, #0
   1afb0:      	bne	0x1ae14 <wlxs_surface_set_alpha_picking_threshold+0x2e4> @ imm = #-0x1a4
   1afb4:      	cmp	r7, #0
   1afb8:      	beq	0x1af2c <wlxs_surface_set_alpha_picking_threshold+0x3fc> @ imm = #-0x94
   1afbc:      	b	0x1ae14 <wlxs_surface_set_alpha_picking_threshold+0x2e4> @ imm = #-0x1b0
   1afc0:      	ldr	r9, [r5, #0x14]
   1afc4:      	cmp	r9, #0
   1afc8:      	beq	0x1afe4 <wlxs_surface_set_alpha_picking_threshold+0x4b4> @ imm = #0x14
   1afcc:      	ldm	r9, {r1, r2}
   1afd0:      	ldr	r0, [sp, #0x14]
   1afd4:      	add	r10, r1, r4
   1afd8:      	str	r10, [r9]
   1afdc:      	add	r11, r2, r0
   1afe0:      	str	r11, [r9, #0x4]
   1afe4:      	ldr	r3, [r5, #0x1c]
   1afe8:      	ldr	r1, [sp, #0x10]
   1afec:      	ldr	lr, [sp, #0x14]
   1aff0:      	cmp	r3, #0
   1aff4:      	lsl	r12, r1, #8
   1aff8:      	str	r12, [sp, #0xc]
   1affc:      	lsl	r2, lr, #8
   1b000:      	beq	0x1b250 <wlxs_surface_set_alpha_picking_threshold+0x720> @ imm = #0x248
   1b004:      	add	r9, r5, #24
   1b008:      	sub	r4, r3, #4
   1b00c:      	cmp	r9, r3
   1b010:      	beq	0x1b120 <wlxs_surface_set_alpha_picking_threshold+0x5f0> @ imm = #0x108
   1b014:      	add	r8, sp, #108
   1b018:      	add	r7, sp, #72
   1b01c:      	mov	r11, r2
   1b020:      	str	r5, [sp, #0x30]
   1b024:      	str	r6, [sp, #0x34]
   1b028:      	b	0x1b068 <wlxs_surface_set_alpha_picking_threshold+0x538> @ imm = #0x38
   1b02c:      	ldr	r6, [r4, #0x38]
   1b030:      	ldr	r10, [r4, #0x3c]
   1b034:      	ldr	r0, [sp, #0xc]
   1b038:      	add	r1, r10, r11
   1b03c:      	str	r1, [r4, #0x3c]
   1b040:      	add	r3, r6, r0
   1b044:      	str	r3, [r4, #0x38]
   1b048:      	mov	r0, r4
   1b04c:      	bl	0x1cd80 <wlxs_view_dirty_transform> @ imm = #0x1d2c
   1b050:      	ldr	r4, [r4, #0x8]
   1b054:      	cmp	r4, #0
   1b058:      	beq	0x1b238 <wlxs_surface_set_alpha_picking_threshold+0x708> @ imm = #0x1d8
   1b05c:      	cmp	r9, r4
   1b060:      	sub	r4, r4, #4
   1b064:      	beq	0x1b118 <wlxs_surface_set_alpha_picking_threshold+0x5e8> @ imm = #0xac
   1b068:      	ldr	r5, [r4, #0x34]
   1b06c:      	cmp	r5, #0
   1b070:      	beq	0x1b02c <wlxs_surface_set_alpha_picking_threshold+0x4fc> @ imm = #-0x4c
   1b074:      	ldr	r12, [r4, #0x24]
   1b078:      	mov	r0, r4
   1b07c:      	ldr	lr, [r4, #0x28]
   1b080:      	add	r10, sp, #76
   1b084:      	ldr	r2, [sp, #0xc]
   1b088:      	add	r5, r11, lr
   1b08c:      	add	r6, r2, r12
   1b090:      	bl	0x1c4b4 <wlxs_view_get_src_width> @ imm = #0x141c
   1b094:      	add	r3, r6, r0
   1b098:      	mov	r0, r4
   1b09c:      	str	r3, [sp, #0x8]
   1b0a0:      	bl	0x1c4d4 <wlxs_view_get_src_height> @ imm = #0x142c
   1b0a4:      	ldr	r1, [sp, #0x8]
   1b0a8:      	str	r6, [sp, #0x48]
   1b0ac:      	str	r5, [sp, #0x4c]
   1b0b0:      	str	r1, [sp, #0x50]
   1b0b4:      	str	r1, [sp, #0x60]
   1b0b8:      	str	r5, [sp, #0x54]
   1b0bc:      	str	r6, [sp, #0x58]
   1b0c0:      	add	r0, r5, r0
   1b0c4:      	str	r0, [sp, #0x5c]
   1b0c8:      	str	r0, [sp, #0x64]
   1b0cc:      	sub	r1, r10, #4
   1b0d0:      	mov	r2, r10
   1b0d4:      	mov	r0, r4
   1b0d8:      	add	r10, r10, #8
   1b0dc:      	bl	0x1c9f4 <wlxs_view_transform_to_global> @ imm = #0x1910
   1b0e0:      	cmp	r10, r8
   1b0e4:      	bne	0x1b0cc <wlxs_surface_set_alpha_picking_threshold+0x59c> @ imm = #-0x20
   1b0e8:      	mov	r5, r4
   1b0ec:      	mov	r6, #0
   1b0f0:      	mov	r12, r7
   1b0f4:      	add	r5, r5, #8
   1b0f8:      	ldr	lr, [r12, r6]!
   1b0fc:      	add	r6, r6, #8
   1b100:      	cmp	r6, #32
   1b104:      	str	lr, [r5, #0x30]
   1b108:      	ldr	r2, [r12, #0x4]
   1b10c:      	str	r2, [r5, #0x34]
   1b110:      	bne	0x1b0f0 <wlxs_surface_set_alpha_picking_threshold+0x5c0> @ imm = #-0x28
   1b114:      	b	0x1b048 <wlxs_surface_set_alpha_picking_threshold+0x518> @ imm = #-0xd4
   1b118:      	ldr	r5, [sp, #0x30]
   1b11c:      	ldr	r6, [sp, #0x34]
   1b120:      	ldr	r11, [r5, #0x8]
   1b124:      	lsrs	r0, r11, #2
   1b128:      	beq	0x1b174 <wlxs_surface_set_alpha_picking_threshold+0x644> @ imm = #0x44
   1b12c:      	ldr	r12, [r5, #0x10]
   1b130:      	mov	r3, #0
   1b134:      	ldr	r10, [sp, #0x10]
   1b138:      	mov	r2, r3
   1b13c:      	ldr	r7, [sp, #0x14]
   1b140:      	ldr	r3, [r12, r3, lsl #2]
   1b144:      	cmp	r3, #0
   1b148:      	beq	0x1b164 <wlxs_surface_set_alpha_picking_threshold+0x634> @ imm = #0x14
   1b14c:      	ldr	lr, [r3]
   1b150:      	ldr	r1, [r3, #0x4]
   1b154:      	rsb	r4, r10, lr
   1b158:      	str	r4, [r3]
   1b15c:      	rsb	r11, r7, r1
   1b160:      	str	r11, [r3, #0x4]
   1b164:      	add	r2, r2, #1
   1b168:      	cmp	r2, r0
   1b16c:      	mov	r3, r2
   1b170:      	bne	0x1b140 <wlxs_surface_set_alpha_picking_threshold+0x610> @ imm = #-0x38
   1b174:      	ldr	r0, [r5, #0x4]
   1b178:      	cmp	r0, #0
   1b17c:      	beq	0x1b280 <wlxs_surface_set_alpha_picking_threshold+0x750> @ imm = #0xfc
   1b180:      	bl	0x10c34 <wlxs_compositor_trigger_update> @ imm = #-0xa554
   1b184:      	b	0x1ade4 <wlxs_surface_set_alpha_picking_threshold+0x2b4> @ imm = #-0x3a8
   1b188:      	ldr	r8, [r5, #0x1c]
   1b18c:      	cmp	r8, #0
   1b190:      	beq	0x1b268 <wlxs_surface_set_alpha_picking_threshold+0x738> @ imm = #0xd0
   1b194:      	add	r4, r5, #24
   1b198:      	sub	r3, r8, #4
   1b19c:      	cmp	r4, r8
   1b1a0:      	bne	0x1b1b4 <wlxs_surface_set_alpha_picking_threshold+0x684> @ imm = #0xc
   1b1a4:      	b	0x1aec8 <wlxs_surface_set_alpha_picking_threshold+0x398> @ imm = #-0x2e4
   1b1a8:      	cmp	r4, r10
   1b1ac:      	sub	r3, r10, #4
   1b1b0:      	beq	0x1aec8 <wlxs_surface_set_alpha_picking_threshold+0x398> @ imm = #-0x2f0
   1b1b4:      	ldr	r11, [r3, #0x20]
   1b1b8:      	cmp	r11, #0
   1b1bc:      	bne	0x1b1d4 <wlxs_surface_set_alpha_picking_threshold+0x6a4> @ imm = #0x10
   1b1c0:      	ldr	r2, [r3, #0x34]
   1b1c4:      	cmp	r2, #0
   1b1c8:      	ldrne	r2, [r3, #0x58]
   1b1cc:      	orrne	r2, r2, #1
   1b1d0:      	strne	r2, [r3, #0x58]
   1b1d4:      	ldr	r10, [r3, #0x8]
   1b1d8:      	cmp	r10, #0
   1b1dc:      	bne	0x1b1a8 <wlxs_surface_set_alpha_picking_threshold+0x678> @ imm = #-0x3c
   1b1e0:      	ldr	r5, [pc, #0xbc]         @ 0x1b2a4 <wlxs_surface_set_alpha_picking_threshold+0x774>
   1b1e4:      	movw	r2, #0x106
   1b1e8:      	ldr	r6, [pc, #0xb8]         @ 0x1b2a8 <wlxs_surface_set_alpha_picking_threshold+0x778>
   1b1ec:      	add	r0, pc, r5
   1b1f0:      	add	r1, pc, r6
   1b1f4:      	bl	0x1ea54 <npe_abort>     @ imm = #0x3858
   1b1f8:      	ldr	r8, [pc, #0xac]         @ 0x1b2ac <wlxs_surface_set_alpha_picking_threshold+0x77c>
   1b1fc:      	mov	r0, #1
   1b200:      	add	r1, pc, r8
   1b204:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0x3694
   1b208:      	ldr	r0, [sp, #0x18]
   1b20c:      	ldr	r1, [sp, #0x24]
   1b210:      	bl	0xca40 <wl_resource_post_event@plt> @ imm = #-0xe7d8
   1b214:      	b	0x1af70 <wlxs_surface_set_alpha_picking_threshold+0x440> @ imm = #-0x2ac
   1b218:      	ldr	r1, [sp, #0x18]
   1b21c:      	mov	r0, r5
   1b220:      	bl	0x1aca4 <wlxs_surface_set_alpha_picking_threshold+0x174> @ imm = #-0x584
   1b224:      	ldr	r3, [sp, #0x14]
   1b228:      	ldr	r1, [sp, #0x10]
   1b22c:      	orr	r12, r3, r1
   1b230:      	str	r12, [sp, #0x20]
   1b234:      	b	0x1ae00 <wlxs_surface_set_alpha_picking_threshold+0x2d0> @ imm = #-0x43c
   1b238:      	ldr	r2, [pc, #0x70]         @ 0x1b2b0 <wlxs_surface_set_alpha_picking_threshold+0x780>
   1b23c:      	ldr	r10, [pc, #0x70]        @ 0x1b2b4 <wlxs_surface_set_alpha_picking_threshold+0x784>
   1b240:      	add	r0, pc, r2
   1b244:      	movw	r2, #0x121
   1b248:      	add	r1, pc, r10
   1b24c:      	bl	0x1ea54 <npe_abort>     @ imm = #0x3800
   1b250:      	ldr	r3, [pc, #0x60]         @ 0x1b2b8 <wlxs_surface_set_alpha_picking_threshold+0x788>
   1b254:      	movw	r2, #0x121
   1b258:      	ldr	r4, [pc, #0x5c]         @ 0x1b2bc <wlxs_surface_set_alpha_picking_threshold+0x78c>
   1b25c:      	add	r0, pc, r3
   1b260:      	add	r1, pc, r4
   1b264:      	bl	0x1ea54 <npe_abort>     @ imm = #0x37e8
   1b268:      	ldr	r7, [pc, #0x50]         @ 0x1b2c0 <wlxs_surface_set_alpha_picking_threshold+0x790>
   1b26c:      	movw	r2, #0x106
   1b270:      	ldr	lr, [pc, #0x4c]         @ 0x1b2c4 <wlxs_surface_set_alpha_picking_threshold+0x794>
   1b274:      	add	r0, pc, r7
   1b278:      	add	r1, pc, lr
   1b27c:      	bl	0x1ea54 <npe_abort>     @ imm = #0x37d0
   1b280:      	ldr	r1, [pc, #0x40]         @ 0x1b2c8 <wlxs_surface_set_alpha_picking_threshold+0x798>
   1b284:      	movw	r2, #0x151
   1b288:      	ldr	r11, [pc, #0x3c]        @ 0x1b2cc <wlxs_surface_set_alpha_picking_threshold+0x79c>
   1b28c:      	ldr	r9, [pc, #0x3c]         @ 0x1b2d0 <wlxs_surface_set_alpha_picking_threshold+0x7a0>
   1b290:      	add	r12, pc, r1
   1b294:      	add	r0, pc, r11
   1b298:      	add	r3, r12, #328
   1b29c:      	add	r1, pc, r9
   1b2a0:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xebe0
   1b2a4:      	andeq	r6, r0, r12, asr #29
   1b2a8:      	muleq	r0, r4, lr
   1b2ac:      	andeq	r7, r0, r12, asr #2
   1b2b0:      	andeq	r6, r0, r8, ror lr
   1b2b4:      	andeq	r6, r0, r12, lsr lr
   1b2b8:      	andeq	r7, r0, r0, lsl r1
   1b2bc:      	andeq	r6, r0, r4, lsr #28
   1b2c0:      	strdeq	r7, r8, [r0], -r8
   1b2c4:      	andeq	r6, r0, r12, lsl #28
   1b2c8:      	andeq	r6, r0, r0, ror #23
   1b2cc:      	andeq	r6, r0, r0, asr #21
   1b2d0:      	andeq	r6, r0, r8, ror #27
   1b2d4:      	push	{r3, r4, r5, r6, r7, lr}
   1b2d8:      	add	r6, r0, #176
   1b2dc:      	mov	r4, r0
   1b2e0:      	add	r0, r0, #60
   1b2e4:      	mov	r1, r6
   1b2e8:      	add	r5, r4, #152
   1b2ec:      	bl	0xc578 <wl_list_insert_list@plt> @ imm = #-0xed7c
   1b2f0:      	mov	r0, r6
   1b2f4:      	bl	0xc590 <wl_list_init@plt> @ imm = #-0xed6c
   1b2f8:      	mov	r1, r5
   1b2fc:      	mov	r0, r4
   1b300:      	bl	0x1ad4c <wlxs_surface_set_alpha_picking_threshold+0x21c> @ imm = #-0x5bc
   1b304:      	ldr	r3, [r4, #0xdc]
   1b308:      	tst	r3, #4
   1b30c:      	bne	0x1b36c <wlxs_surface_set_alpha_picking_threshold+0x83c> @ imm = #0x58
   1b310:      	tst	r3, #2
   1b314:      	addeq	r0, r4, #8
   1b318:      	addeq	r6, r4, #16
   1b31c:      	beq	0x1b350 <wlxs_surface_set_alpha_picking_threshold+0x820> @ imm = #0x2c
   1b320:      	add	r7, r4, #8
   1b324:      	add	r6, r4, #16
   1b328:      	add	r1, r4, #208
   1b32c:      	mov	r0, r7
   1b330:      	bl	0xc5a8 <wl_array_copy@plt> @ imm = #-0xed90
   1b334:      	mov	r0, r7
   1b338:      	mov	r1, r6
   1b33c:      	bl	0x1a7f4 <wlxs_surface_damage+0x60> @ imm = #-0xb50
   1b340:      	ldr	r1, [r4, #0xdc]
   1b344:      	mov	r0, r7
   1b348:      	bic	r2, r1, #2
   1b34c:      	str	r2, [r4, #0xdc]
   1b350:      	mov	r1, r6
   1b354:      	mov	r2, #1
   1b358:      	bl	0x1a854 <wlxs_surface_damage+0xc0> @ imm = #-0xb0c
   1b35c:      	mov	r0, r4
   1b360:      	mov	r1, r5
   1b364:      	pop	{r3, r4, r5, r6, r7, lr}
   1b368:      	b	0x19eb0 <wlxs_shell_install_plugin+0xc04> @ imm = #-0x14c0
   1b36c:      	mov	r0, r4
   1b370:      	mov	r1, r5
   1b374:      	bl	0x1a0bc <wlxs_shell_install_plugin+0xe10> @ imm = #-0x12c0
   1b378:      	ldr	r3, [r4, #0xdc]
   1b37c:      	b	0x1b310 <wlxs_surface_set_alpha_picking_threshold+0x7e0> @ imm = #-0x74
   1b380:      	ldr	r12, [r0]
   1b384:      	push	{r3, r4, r5, r6, r7, lr}
   1b388:      	lsrs	r3, r12, #2
   1b38c:      	mov	r7, r0
   1b390:      	mov	r6, r1
   1b394:      	popeq	{r3, r4, r5, r6, r7, pc}
   1b398:      	mov	r3, #0
   1b39c:      	mov	r4, r3
   1b3a0:      	ldr	r2, [r6]
   1b3a4:      	ldr	r5, [r2, r3, lsl #2]
   1b3a8:      	cmp	r5, #0
   1b3ac:      	beq	0x1b3cc <wlxs_surface_set_alpha_picking_threshold+0x89c> @ imm = #0x18
   1b3b0:      	ldr	r0, [r5, #0xc]
   1b3b4:      	bl	0x1b2d4 <wlxs_surface_set_alpha_picking_threshold+0x7a4> @ imm = #-0xe8
   1b3b8:      	ldr	r1, [r5, #0xc]
   1b3bc:      	add	r0, r1, #8
   1b3c0:      	add	r1, r1, #16
   1b3c4:      	bl	0x1b380 <wlxs_surface_set_alpha_picking_threshold+0x850> @ imm = #-0x4c
   1b3c8:      	ldr	r12, [r7]
   1b3cc:      	add	r4, r4, #1
   1b3d0:      	cmp	r4, r12, lsr #2
   1b3d4:      	mov	r3, r4
   1b3d8:      	blo	0x1b3a0 <wlxs_surface_set_alpha_picking_threshold+0x870> @ imm = #-0x40
   1b3dc:      	pop	{r3, r4, r5, r6, r7, pc}
   1b3e0:      	push	{r3, lr}
   1b3e4:      	mov	r0, r1
   1b3e8:      	bl	0x1a170 <wlxs_shell_install_plugin+0xec4> @ imm = #-0x1280
   1b3ec:      	cmp	r0, #0
   1b3f0:      	popeq	{r3, pc}
   1b3f4:      	ldr	r12, [r0, #0x8]
   1b3f8:      	mov	r2, #0
   1b3fc:      	str	r2, [r0, #0x24]
   1b400:      	cmp	r12, r2
   1b404:      	beq	0x1b43c <wlxs_surface_set_alpha_picking_threshold+0x90c> @ imm = #0x30
   1b408:      	ldr	r3, [r12, #0x14]
   1b40c:      	cmp	r3, #0
   1b410:      	popeq	{r3, pc}
   1b414:      	ldr	r1, [r3, #0x24]
   1b418:      	cmp	r1, #0
   1b41c:      	bne	0x1b430 <wlxs_surface_set_alpha_picking_threshold+0x900> @ imm = #0xc
   1b420:      	ldr	r12, [r3, #0x8]
   1b424:      	cmp	r12, #0
   1b428:      	bne	0x1b408 <wlxs_surface_set_alpha_picking_threshold+0x8d8> @ imm = #-0x28
   1b42c:      	pop	{r3, pc}
   1b430:      	ldr	r0, [r0, #0xc]
   1b434:      	pop	{r3, lr}
   1b438:      	b	0x1b2d4 <wlxs_surface_set_alpha_picking_threshold+0x7a4> @ imm = #-0x16c
   1b43c:      	ldr	r0, [pc, #0x1c]         @ 0x1b460 <wlxs_surface_set_alpha_picking_threshold+0x930>
   1b440:      	movw	r2, #0x4bf
   1b444:      	ldr	r3, [pc, #0x18]         @ 0x1b464 <wlxs_surface_set_alpha_picking_threshold+0x934>
   1b448:      	ldr	r1, [pc, #0x18]         @ 0x1b468 <wlxs_surface_set_alpha_picking_threshold+0x938>
   1b44c:      	add	lr, pc, r0
   1b450:      	add	r0, pc, r3
   1b454:      	add	r3, lr, #356
   1b458:      	add	r1, pc, r1
   1b45c:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xed9c
   1b460:      	andeq	r6, r0, r4, lsr #20
   1b464:      	andeq	r6, r0, r4, lsr pc
   1b468:      	andeq	r6, r0, r12, lsr #24
   1b46c:      	push	{r3, r4, r5, r6, r7, lr}
   1b470:      	mov	r5, r0
   1b474:      	ldr	lr, [r0, #0x14]
   1b478:      	b	0x1b480 <wlxs_surface_set_alpha_picking_threshold+0x950> @ imm = #0x0
   1b47c:      	ldr	lr, [r3, #0x14]
   1b480:      	cmp	lr, #0
   1b484:      	beq	0x1b4a0 <wlxs_surface_set_alpha_picking_threshold+0x970> @ imm = #0x14
   1b488:      	ldr	r2, [lr, #0x24]
   1b48c:      	cmp	r2, #0
   1b490:      	bne	0x1b504 <wlxs_surface_set_alpha_picking_threshold+0x9d4> @ imm = #0x6c
   1b494:      	ldr	r3, [lr, #0x8]
   1b498:      	cmp	r3, #0
   1b49c:      	bne	0x1b47c <wlxs_surface_set_alpha_picking_threshold+0x94c> @ imm = #-0x28
   1b4a0:      	ldr	r0, [r5, #0xdc]
   1b4a4:      	cmp	r0, #0
   1b4a8:      	beq	0x1b510 <wlxs_surface_set_alpha_picking_threshold+0x9e0> @ imm = #0x60
   1b4ac:      	mov	r0, r5
   1b4b0:      	add	r4, r5, #8
   1b4b4:      	bl	0x198a0 <wlxs_shell_install_plugin+0x5f4> @ imm = #-0x1c1c
   1b4b8:      	mov	r0, r5
   1b4bc:      	bl	0x1b2d4 <wlxs_surface_set_alpha_picking_threshold+0x7a4> @ imm = #-0x1f0
   1b4c0:      	add	r6, r5, #16
   1b4c4:      	mov	r0, r4
   1b4c8:      	mov	r1, r6
   1b4cc:      	bl	0x1b380 <wlxs_surface_set_alpha_picking_threshold+0x850> @ imm = #-0x154
   1b4d0:      	ldr	r0, [r5, #0x38]
   1b4d4:      	add	r5, r5, #52
   1b4d8:      	cmp	r5, r0
   1b4dc:      	ldr	r4, [r0, #0x4]
   1b4e0:      	popeq	{r3, r4, r5, r6, r7, pc}
   1b4e4:      	ldr	r3, [r0, #0x8]
   1b4e8:      	mov	r1, #0
   1b4ec:      	blx	r3
   1b4f0:      	cmp	r5, r4
   1b4f4:      	mov	r0, r4
   1b4f8:      	ldr	r4, [r4, #0x4]
   1b4fc:      	bne	0x1b4e4 <wlxs_surface_set_alpha_picking_threshold+0x9b4> @ imm = #-0x20
   1b500:      	pop	{r3, r4, r5, r6, r7, pc}
   1b504:      	mov	r0, r5
   1b508:      	bl	0x198a0 <wlxs_shell_install_plugin+0x5f4> @ imm = #-0x1c70
   1b50c:      	b	0x1b4d0 <wlxs_surface_set_alpha_picking_threshold+0x9a0> @ imm = #-0x44
   1b510:      	add	r0, r5, #184
   1b514:      	bl	0x18544 <wlxs_region_empty> @ imm = #-0x2fd8
   1b518:      	cmp	r0, #0
   1b51c:      	beq	0x1b4ac <wlxs_surface_set_alpha_picking_threshold+0x97c> @ imm = #-0x78
   1b520:      	add	r0, r5, #176
   1b524:      	bl	0xc92c <wl_list_empty@plt> @ imm = #-0xec00
   1b528:      	cmp	r0, #0
   1b52c:      	beq	0x1b4ac <wlxs_surface_set_alpha_picking_threshold+0x97c> @ imm = #-0x88
   1b530:      	add	r4, r5, #104
   1b534:      	add	r0, r5, #60
   1b538:      	add	r7, r5, #80
   1b53c:      	mov	r1, r4
   1b540:      	bl	0xc578 <wl_list_insert_list@plt> @ imm = #-0xefd0
   1b544:      	mov	r0, r4
   1b548:      	bl	0xc590 <wl_list_init@plt> @ imm = #-0xefc0
   1b54c:      	mov	r1, r7
   1b550:      	mov	r0, r5
   1b554:      	bl	0x1ad4c <wlxs_surface_set_alpha_picking_threshold+0x21c> @ imm = #-0x810
   1b558:      	ldr	r1, [r5, #0x94]
   1b55c:      	tst	r1, #4
   1b560:      	beq	0x1b574 <wlxs_surface_set_alpha_picking_threshold+0xa44> @ imm = #0xc
   1b564:      	mov	r1, r7
   1b568:      	mov	r0, r5
   1b56c:      	bl	0x1a0bc <wlxs_shell_install_plugin+0xe10> @ imm = #-0x14b8
   1b570:      	ldr	r1, [r5, #0x94]
   1b574:      	tst	r1, #2
   1b578:      	add	r4, r5, #8
   1b57c:      	add	r6, r5, #16
   1b580:      	beq	0x1b5a8 <wlxs_surface_set_alpha_picking_threshold+0xa78> @ imm = #0x20
   1b584:      	add	r1, r5, #136
   1b588:      	mov	r0, r4
   1b58c:      	bl	0xc5a8 <wl_array_copy@plt> @ imm = #-0xefec
   1b590:      	mov	r0, r4
   1b594:      	mov	r1, r6
   1b598:      	bl	0x1a7f4 <wlxs_surface_damage+0x60> @ imm = #-0xdac
   1b59c:      	ldr	r12, [r5, #0x94]
   1b5a0:      	bic	r2, r12, #2
   1b5a4:      	str	r2, [r5, #0x94]
   1b5a8:      	mov	r0, r4
   1b5ac:      	mov	r1, r6
   1b5b0:      	mov	r2, #0
   1b5b4:      	bl	0x1a854 <wlxs_surface_damage+0xc0> @ imm = #-0xd68
   1b5b8:      	mov	r0, r5
   1b5bc:      	mov	r1, r7
   1b5c0:      	bl	0x19eb0 <wlxs_shell_install_plugin+0xc04> @ imm = #-0x1718
   1b5c4:      	b	0x1b4c4 <wlxs_surface_set_alpha_picking_threshold+0x994> @ imm = #-0x108
   1b5c8:      	push	{r3, lr}
   1b5cc:      	mov	r0, r1
   1b5d0:      	bl	0xc674 <wl_resource_get_user_data@plt> @ imm = #-0xef64
   1b5d4:      	pop	{r3, lr}
   1b5d8:      	b	0x1b46c <wlxs_surface_set_alpha_picking_threshold+0x93c> @ imm = #-0x174

0001b5dc <wlxs_surface_frame>:
   1b5dc:      	push	{r3, r4, r5, r6, r7, lr}
   1b5e0:      	subs	r5, r0, #0
   1b5e4:      	ldr	r4, [pc, #0xb4]         @ 0x1b6a0 <wlxs_surface_frame+0xc4>
   1b5e8:      	mov	r6, r1
   1b5ec:      	add	r4, pc, r4
   1b5f0:      	beq	0x1b67c <wlxs_surface_frame+0xa0> @ imm = #0x84
   1b5f4:      	ldr	r0, [r5]
   1b5f8:      	cmp	r0, #0
   1b5fc:      	beq	0x1b658 <wlxs_surface_frame+0x7c> @ imm = #0x54
   1b600:      	bl	0xc4d0 <wl_resource_get_client@plt> @ imm = #-0xf138
   1b604:      	ldr	r1, [pc, #0x98]         @ 0x1b6a4 <wlxs_surface_frame+0xc8>
   1b608:      	mov	r3, r6
   1b60c:      	mov	r2, #1
   1b610:      	ldr	r1, [r4, r1]
   1b614:      	mov	r7, r0
   1b618:      	bl	0xc824 <wl_resource_create@plt> @ imm = #-0xedfc
   1b61c:      	subs	r6, r0, #0
   1b620:      	beq	0x1b64c <wlxs_surface_frame+0x70> @ imm = #0x24
   1b624:      	ldr	r2, [pc, #0x7c]         @ 0x1b6a8 <wlxs_surface_frame+0xcc>
   1b628:      	add	r1, pc, r2
   1b62c:      	bl	0xc5fc <wl_resource_set_destructor@plt> @ imm = #-0xf038
   1b630:      	mov	r0, r6
   1b634:      	ldr	r5, [r5, #0x68]
   1b638:      	bl	0xc9d4 <wl_resource_get_link@plt> @ imm = #-0xec6c
   1b63c:      	mov	r1, r0
   1b640:      	mov	r0, r5
   1b644:      	pop	{r3, r4, r5, r6, r7, lr}
   1b648:      	b	0xc86c <wl_list_insert@plt> @ imm = #-0xede4
   1b64c:      	mov	r0, r7
   1b650:      	pop	{r3, r4, r5, r6, r7, lr}
   1b654:      	b	0xc4f4 <wl_client_post_no_memory@plt> @ imm = #-0xf168
   1b658:      	ldr	r3, [pc, #0x4c]         @ 0x1b6ac <wlxs_surface_frame+0xd0>
   1b65c:      	mov	r2, #940
   1b660:      	ldr	r0, [pc, #0x48]         @ 0x1b6b0 <wlxs_surface_frame+0xd4>
   1b664:      	ldr	lr, [pc, #0x48]         @ 0x1b6b4 <wlxs_surface_frame+0xd8>
   1b668:      	add	r12, pc, r3
   1b66c:      	add	r0, pc, r0
   1b670:      	add	r3, r12, #380
   1b674:      	add	r1, pc, lr
   1b678:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xefb8
   1b67c:      	ldr	r4, [pc, #0x34]         @ 0x1b6b8 <wlxs_surface_frame+0xdc>
   1b680:      	movw	r2, #0x3ab
   1b684:      	ldr	r1, [pc, #0x30]         @ 0x1b6bc <wlxs_surface_frame+0xe0>
   1b688:      	ldr	r6, [pc, #0x30]         @ 0x1b6c0 <wlxs_surface_frame+0xe4>
   1b68c:      	add	r7, pc, r4
   1b690:      	add	r0, pc, r1
   1b694:      	add	r3, r7, #380
   1b698:      	add	r1, pc, r6
   1b69c:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xefdc
   1b6a0:      	andeq	r0, r1, r8, lsr r4
   1b6a4:      	andeq	r0, r0, r12, asr r2
   1b6a8:      	<unknown>
   1b6ac:      	andeq	r6, r0, r8, lsl #16
   1b6b0:      	strheq	r6, [r0], -r8
   1b6b4:      	andeq	r6, r0, r0, lsl r10
   1b6b8:      	andeq	r6, r0, r4, ror #15
   1b6bc:      	andeq	r5, r0, r12, lsr #18
   1b6c0:      	andeq	r6, r0, r12, ror #19
   1b6c4:      	push	{r4, lr}
   1b6c8:      	mov	r0, r1
   1b6cc:      	mov	r4, r2
   1b6d0:      	bl	0xc674 <wl_resource_get_user_data@plt> @ imm = #-0xf064
   1b6d4:      	mov	r1, r4
   1b6d8:      	pop	{r4, lr}
   1b6dc:      	b	0x1b5dc <wlxs_surface_frame> @ imm = #-0x108
   1b6e0:      	str	lr, [sp, #-0x4]!
   1b6e4:      	sub	sp, sp, #12
   1b6e8:      	mov	r3, r1
   1b6ec:      	mov	r1, #0
   1b6f0:      	str	r2, [sp]
   1b6f4:      	mov	r2, r1
   1b6f8:      	bl	0x19a4c <wlxs_shell_install_plugin+0x7a0> @ imm = #-0x1cb4
   1b6fc:      	add	sp, sp, #12
   1b700:      	ldr	pc, [sp], #4
   1b704:      	push	{r3, lr}
   1b708:      	add	r0, r0, #68
   1b70c:      	bl	0x17990 <wlxs_region_capacity> @ imm = #-0x3d84
   1b710:      	rsbs	r0, r0, #1
   1b714:      	movlo	r0, #0
   1b718:      	pop	{r3, pc}

0001b71c <wlxs_surface_create_subsurface>:
   1b71c:      	push	{r3, r4, r5, r6, r7, r8, r9, lr}
   1b720:      	subs	r8, r2, #0
   1b724:      	ldr	r5, [pc, #0x25c]        @ 0x1b988 <wlxs_surface_create_subsurface+0x26c>
   1b728:      	mov	r4, r0
   1b72c:      	mov	r7, r1
   1b730:      	add	r5, pc, r5
   1b734:      	beq	0x1b8d4 <wlxs_surface_create_subsurface+0x1b8> @ imm = #0x198
   1b738:      	ldr	r0, [r0]
   1b73c:      	cmp	r0, #0
   1b740:      	beq	0x1b91c <wlxs_surface_create_subsurface+0x200> @ imm = #0x1d4
   1b744:      	ldr	r6, [r4, #0x14]
   1b748:      	cmp	r6, #0
   1b74c:      	bne	0x1b8f8 <wlxs_surface_create_subsurface+0x1dc> @ imm = #0x1a4
   1b750:      	bl	0xc4d0 <wl_resource_get_client@plt> @ imm = #-0xf288
   1b754:      	ldr	r1, [pc, #0x230]        @ 0x1b98c <wlxs_surface_create_subsurface+0x270>
   1b758:      	mov	r3, r7
   1b75c:      	mov	r2, #1
   1b760:      	ldr	r1, [r5, r1]
   1b764:      	bl	0xc824 <wl_resource_create@plt> @ imm = #-0xef48
   1b768:      	subs	r7, r0, #0
   1b76c:      	popeq	{r3, r4, r5, r6, r7, r8, r9, pc}
   1b770:      	mov	r0, #1
   1b774:      	mov	r1, #40
   1b778:      	bl	0xc62c <calloc@plt>     @ imm = #-0xf154
   1b77c:      	subs	r5, r0, #0
   1b780:      	mov	r0, r7
   1b784:      	beq	0x1b844 <wlxs_surface_create_subsurface+0x128> @ imm = #0xb8
   1b788:      	ldr	r2, [pc, #0x200]        @ 0x1b990 <wlxs_surface_create_subsurface+0x274>
   1b78c:      	ldr	r3, [pc, #0x200]        @ 0x1b994 <wlxs_surface_create_subsurface+0x278>
   1b790:      	add	r1, pc, r2
   1b794:      	mov	r2, r5
   1b798:      	add	r3, pc, r3
   1b79c:      	bl	0xc74c <wl_resource_set_implementation@plt> @ imm = #-0xf058
   1b7a0:      	str	r7, [r5, #0x10]
   1b7a4:      	str	r4, [r5, #0xc]
   1b7a8:      	mov	r0, r4
   1b7ac:      	str	r6, [r5, #0x24]
   1b7b0:      	mov	r1, r8
   1b7b4:      	str	r5, [r4, #0x14]
   1b7b8:      	bl	0x1abc8 <wlxs_surface_set_alpha_picking_threshold+0x98> @ imm = #-0xbf8
   1b7bc:      	cmp	r0, #0
   1b7c0:      	beq	0x1b7d8 <wlxs_surface_create_subsurface+0xbc> @ imm = #0x10
   1b7c4:      	ldr	r2, [pc, #0x1cc]        @ 0x1b998 <wlxs_surface_create_subsurface+0x27c>
   1b7c8:      	mov	r0, r6
   1b7cc:      	pop	{r3, r4, r5, r6, r7, r8, r9, lr}
   1b7d0:      	add	r1, pc, r2
   1b7d4:      	b	0x1e8a0 <wlxs_log>      @ imm = #0x30c4
   1b7d8:      	ldr	r0, [r8, #0x8]
   1b7dc:      	cmp	r0, #0
   1b7e0:      	addne	r6, r8, #8
   1b7e4:      	bne	0x1b868 <wlxs_surface_create_subsurface+0x14c> @ imm = #0x7c
   1b7e8:      	ldr	r6, [r8, #0x88]
   1b7ec:      	cmp	r6, #0
   1b7f0:      	bne	0x1b964 <wlxs_surface_create_subsurface+0x248> @ imm = #0x16c
   1b7f4:      	ldr	r9, [r8, #0x14]
   1b7f8:      	cmp	r9, #0
   1b7fc:      	beq	0x1b80c <wlxs_surface_create_subsurface+0xf0> @ imm = #0x8
   1b800:      	ldr	r12, [r8, #0xd0]
   1b804:      	cmp	r12, #0
   1b808:      	bne	0x1b940 <wlxs_surface_create_subsurface+0x224> @ imm = #0x130
   1b80c:      	add	r6, r8, #8
   1b810:      	mov	r1, #4
   1b814:      	mov	r0, r6
   1b818:      	bl	0xc77c <wl_array_add@plt> @ imm = #-0xf0a4
   1b81c:      	subs	r1, r0, #0
   1b820:      	beq	0x1b840 <wlxs_surface_create_subsurface+0x124> @ imm = #0x18
   1b824:      	mov	r9, #0
   1b828:      	add	r0, r8, #136
   1b82c:      	str	r9, [r1]
   1b830:      	mov	r1, #4
   1b834:      	bl	0xc77c <wl_array_add@plt> @ imm = #-0xf0c0
   1b838:      	cmp	r0, #0
   1b83c:      	bne	0x1b84c <wlxs_surface_create_subsurface+0x130> @ imm = #0x8
   1b840:      	mov	r0, r7
   1b844:      	pop	{r3, r4, r5, r6, r7, r8, r9, lr}
   1b848:      	b	0xc614 <wl_resource_destroy@plt> @ imm = #-0xf23c
   1b84c:      	str	r9, [r0]
   1b850:      	mov	r1, #4
   1b854:      	add	r0, r8, #208
   1b858:      	bl	0xc77c <wl_array_add@plt> @ imm = #-0xf0e4
   1b85c:      	cmp	r0, #0
   1b860:      	beq	0x1b840 <wlxs_surface_create_subsurface+0x124> @ imm = #-0x28
   1b864:      	str	r9, [r0]
   1b868:      	mov	r0, r6
   1b86c:      	mov	r1, #4
   1b870:      	bl	0xc77c <wl_array_add@plt> @ imm = #-0xf0fc
   1b874:      	cmp	r0, #0
   1b878:      	beq	0x1b840 <wlxs_surface_create_subsurface+0x124> @ imm = #-0x40
   1b87c:      	str	r5, [r0]
   1b880:      	mov	r1, #4
   1b884:      	add	r0, r8, #136
   1b888:      	bl	0xc77c <wl_array_add@plt> @ imm = #-0xf114
   1b88c:      	cmp	r0, #0
   1b890:      	beq	0x1b840 <wlxs_surface_create_subsurface+0x124> @ imm = #-0x58
   1b894:      	str	r5, [r0]
   1b898:      	mov	r1, #4
   1b89c:      	add	r0, r8, #208
   1b8a0:      	bl	0xc77c <wl_array_add@plt> @ imm = #-0xf12c
   1b8a4:      	cmp	r0, #0
   1b8a8:      	beq	0x1b840 <wlxs_surface_create_subsurface+0x124> @ imm = #-0x70
   1b8ac:      	str	r5, [r0]
   1b8b0:      	mov	r0, r4
   1b8b4:      	str	r8, [r5, #0x8]
   1b8b8:      	bl	0x1a794 <wlxs_surface_damage> @ imm = #-0x112c
   1b8bc:      	add	r0, r4, #8
   1b8c0:      	add	r1, r4, #16
   1b8c4:      	bl	0x1a7f4 <wlxs_surface_damage+0x60> @ imm = #-0x10d8
   1b8c8:      	mov	r0, r8
   1b8cc:      	pop	{r3, r4, r5, r6, r7, r8, r9, lr}
   1b8d0:      	b	0x1a014 <wlxs_shell_install_plugin+0xd68> @ imm = #-0x18c4
   1b8d4:      	ldr	r3, [pc, #0xc0]         @ 0x1b99c <wlxs_surface_create_subsurface+0x280>
   1b8d8:      	movw	r2, #0x506
   1b8dc:      	ldr	r0, [pc, #0xbc]         @ 0x1b9a0 <wlxs_surface_create_subsurface+0x284>
   1b8e0:      	ldr	r12, [pc, #0xbc]        @ 0x1b9a4 <wlxs_surface_create_subsurface+0x288>
   1b8e4:      	add	r6, pc, r3
   1b8e8:      	add	r0, pc, r0
   1b8ec:      	add	r3, r6, #400
   1b8f0:      	add	r1, pc, r12
   1b8f4:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xf234
   1b8f8:      	ldr	r12, [pc, #0xa8]        @ 0x1b9a8 <wlxs_surface_create_subsurface+0x28c>
   1b8fc:      	movw	r2, #0x508
   1b900:      	ldr	r9, [pc, #0xa4]         @ 0x1b9ac <wlxs_surface_create_subsurface+0x290>
   1b904:      	ldr	r4, [pc, #0xa4]         @ 0x1b9b0 <wlxs_surface_create_subsurface+0x294>
   1b908:      	add	r1, pc, r12
   1b90c:      	add	r3, r1, #400
   1b910:      	add	r0, pc, r9
   1b914:      	add	r1, pc, r4
   1b918:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xf258
   1b91c:      	ldr	r8, [pc, #0x90]         @ 0x1b9b4 <wlxs_surface_create_subsurface+0x298>
   1b920:      	movw	r2, #0x507
   1b924:      	ldr	r7, [pc, #0x8c]         @ 0x1b9b8 <wlxs_surface_create_subsurface+0x29c>
   1b928:      	ldr	r5, [pc, #0x8c]         @ 0x1b9bc <wlxs_surface_create_subsurface+0x2a0>
   1b92c:      	add	lr, pc, r8
   1b930:      	add	r0, pc, r7
   1b934:      	add	r3, lr, #400
   1b938:      	add	r1, pc, r5
   1b93c:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xf27c
   1b940:      	ldr	r4, [pc, #0x78]         @ 0x1b9c0 <wlxs_surface_create_subsurface+0x2a4>
   1b944:      	movw	r2, #0x4ea
   1b948:      	ldr	lr, [pc, #0x74]         @ 0x1b9c4 <wlxs_surface_create_subsurface+0x2a8>
   1b94c:      	ldr	r7, [pc, #0x74]         @ 0x1b9c8 <wlxs_surface_create_subsurface+0x2ac>
   1b950:      	add	r8, pc, r4
   1b954:      	add	r0, pc, lr
   1b958:      	add	r3, r8, #132
   1b95c:      	add	r1, pc, r7
   1b960:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xf2a0
   1b964:      	ldr	r5, [pc, #0x60]         @ 0x1b9cc <wlxs_surface_create_subsurface+0x2b0>
   1b968:      	movw	r2, #0x4e9
   1b96c:      	ldr	r0, [pc, #0x5c]         @ 0x1b9d0 <wlxs_surface_create_subsurface+0x2b4>
   1b970:      	ldr	r6, [pc, #0x5c]         @ 0x1b9d4 <wlxs_surface_create_subsurface+0x2b8>
   1b974:      	add	r3, pc, r5
   1b978:      	add	r0, pc, r0
   1b97c:      	add	r3, r3, #132
   1b980:      	add	r1, pc, r6
   1b984:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xf2c4
   1b988:      	strdeq	r0, r1, [r1], -r4
   1b98c:      	andeq	r0, r0, r0, asr #4
   1b990:      	andeq	r0, r1, r8, lsr r1
   1b994:      	<unknown>
   1b998:      	andeq	r6, r0, r12, ror #23
   1b99c:      	andeq	r6, r0, r12, lsl #11
   1b9a0:      	andeq	r6, r0, r8, lsr #21
   1b9a4:      	muleq	r0, r4, r7
   1b9a8:      	andeq	r6, r0, r8, ror #10
   1b9ac:      	andeq	r6, r0, r8, lsl #21
   1b9b0:      	andeq	r6, r0, r0, ror r7
   1b9b4:      	andeq	r6, r0, r4, asr #10
   1b9b8:      	strdeq	r6, r7, [r0], -r4
   1b9bc:      	andeq	r6, r0, r12, asr #14
   1b9c0:      	andeq	r6, r0, r0, lsr #10
   1b9c4:      	strheq	r6, [r0], -r0
   1b9c8:      	andeq	r6, r0, r8, lsr #14
   1b9cc:      	strdeq	r6, r7, [r0], -r12
   1b9d0:      	andeq	r6, r0, r0, ror #16
   1b9d4:      	andeq	r6, r0, r4, lsl #14

0001b9d8 <wlxs_surface_post_frame>:
   1b9d8:      	push	{r3, r4, r5, r6, r7, lr}
   1b9dc:      	subs	r6, r0, #0
   1b9e0:      	beq	0x1ba80 <wlxs_surface_post_frame+0xa8> @ imm = #0x98
   1b9e4:      	bl	0x1ecd8 <wlxs_timestamp> @ imm = #0x32ec
   1b9e8:      	mov	r7, r0
   1b9ec:      	ldr	r0, [r6, #0x40]
   1b9f0:      	cmp	r0, #0
   1b9f4:      	beq	0x1ba68 <wlxs_surface_post_frame+0x90> @ imm = #0x6c
   1b9f8:      	add	r6, r6, #60
   1b9fc:      	ldr	r4, [r0, #0x4]
   1ba00:      	cmp	r0, r6
   1ba04:      	bne	0x1ba14 <wlxs_surface_post_frame+0x3c> @ imm = #0x8
   1ba08:      	b	0x1ba44 <wlxs_surface_post_frame+0x6c> @ imm = #0x34
   1ba0c:      	mov	r0, r4
   1ba10:      	mov	r4, r3
   1ba14:      	bl	0xc830 <wl_resource_from_link@plt> @ imm = #-0xf1ec
   1ba18:      	mov	r1, #0
   1ba1c:      	mov	r2, r7
   1ba20:      	mov	r5, r0
   1ba24:      	bl	0xca40 <wl_resource_post_event@plt> @ imm = #-0xefec
   1ba28:      	mov	r0, r5
   1ba2c:      	bl	0xc614 <wl_resource_destroy@plt> @ imm = #-0xf420
   1ba30:      	cmp	r4, #0
   1ba34:      	beq	0x1ba50 <wlxs_surface_post_frame+0x78> @ imm = #0x14
   1ba38:      	cmp	r6, r4
   1ba3c:      	ldr	r3, [r4, #0x4]
   1ba40:      	bne	0x1ba0c <wlxs_surface_post_frame+0x34> @ imm = #-0x3c
   1ba44:      	mov	r0, r6
   1ba48:      	pop	{r3, r4, r5, r6, r7, lr}
   1ba4c:      	b	0xc590 <wl_list_init@plt> @ imm = #-0xf4c4
   1ba50:      	ldr	r0, [pc, #0x4c]         @ 0x1baa4 <wlxs_surface_post_frame+0xcc>
   1ba54:      	movw	r2, #0x53e
   1ba58:      	ldr	r1, [pc, #0x48]         @ 0x1baa8 <wlxs_surface_post_frame+0xd0>
   1ba5c:      	add	r0, pc, r0
   1ba60:      	add	r1, pc, r1
   1ba64:      	bl	0x1ea54 <npe_abort>     @ imm = #0x2fe8
   1ba68:      	ldr	r2, [pc, #0x3c]         @ 0x1baac <wlxs_surface_post_frame+0xd4>
   1ba6c:      	ldr	r12, [pc, #0x3c]        @ 0x1bab0 <wlxs_surface_post_frame+0xd8>
   1ba70:      	add	r0, pc, r2
   1ba74:      	movw	r2, #0x53e
   1ba78:      	add	r1, pc, r12
   1ba7c:      	bl	0x1ea54 <npe_abort>     @ imm = #0x2fd0
   1ba80:      	ldr	lr, [pc, #0x2c]         @ 0x1bab4 <wlxs_surface_post_frame+0xdc>
   1ba84:      	movw	r2, #0x53a
   1ba88:      	ldr	r6, [pc, #0x28]         @ 0x1bab8 <wlxs_surface_post_frame+0xe0>
   1ba8c:      	ldr	r5, [pc, #0x28]         @ 0x1babc <wlxs_surface_post_frame+0xe4>
   1ba90:      	add	r7, pc, lr
   1ba94:      	add	r0, pc, r6
   1ba98:      	add	r3, r7, #432
   1ba9c:      	add	r1, pc, r5
   1baa0:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xf3e0
   1baa4:      	andeq	r6, r0, r0, lsl #13
   1baa8:      	andeq	r6, r0, r4, lsr #12
   1baac:      	andeq	r5, r0, r4, asr r5
   1bab0:      	andeq	r6, r0, r12, lsl #12
   1bab4:      	andeq	r6, r0, r0, ror #7
   1bab8:      	andeq	r5, r0, r8, lsr #10
   1babc:      	andeq	r6, r0, r8, ror #11
   1bac0:      	ldr	r12, [r0, #0x1c]
   1bac4:      	push	{r4, r5, r6, lr}
   1bac8:      	cmp	r12, #0
   1bacc:      	beq	0x1bb48 <wlxs_surface_post_frame+0x170> @ imm = #0x74
   1bad0:      	add	r5, r0, #24
   1bad4:      	sub	r4, r12, #4
   1bad8:      	cmp	r5, r12
   1badc:      	beq	0x1bb0c <wlxs_surface_post_frame+0x134> @ imm = #0x28
   1bae0:      	cmp	r4, r1
   1bae4:      	bne	0x1baf4 <wlxs_surface_post_frame+0x11c> @ imm = #0x8
   1bae8:      	b	0x1bb60 <wlxs_surface_post_frame+0x188> @ imm = #0x70
   1baec:      	cmp	r1, r4
   1baf0:      	beq	0x1bb60 <wlxs_surface_post_frame+0x188> @ imm = #0x68
   1baf4:      	ldr	r12, [r12, #0x4]
   1baf8:      	cmp	r12, #0
   1bafc:      	beq	0x1bb70 <wlxs_surface_post_frame+0x198> @ imm = #0x6c
   1bb00:      	cmp	r5, r12
   1bb04:      	sub	r4, r12, #4
   1bb08:      	bne	0x1baec <wlxs_surface_post_frame+0x114> @ imm = #-0x24
   1bb0c:      	ldr	r4, [r0, #0x14]
   1bb10:      	cmp	r4, #0
   1bb14:      	beq	0x1bb68 <wlxs_surface_post_frame+0x190> @ imm = #0x4c
   1bb18:      	ldr	r0, [r4, #0x8]
   1bb1c:      	ldr	r5, [r4]
   1bb20:      	ldr	r6, [r2]
   1bb24:      	ldr	r12, [r0, #0x1c]
   1bb28:      	add	r5, r6, r5
   1bb2c:      	str	r5, [r2]
   1bb30:      	cmp	r12, #0
   1bb34:      	ldr	r5, [r3]
   1bb38:      	ldr	r4, [r4, #0x4]
   1bb3c:      	add	r5, r5, r4
   1bb40:      	str	r5, [r3]
   1bb44:      	bne	0x1bad0 <wlxs_surface_post_frame+0xf8> @ imm = #-0x7c
   1bb48:      	ldr	r2, [pc, #0x38]         @ 0x1bb88 <wlxs_surface_post_frame+0x1b0>
   1bb4c:      	ldr	r3, [pc, #0x38]         @ 0x1bb8c <wlxs_surface_post_frame+0x1b4>
   1bb50:      	add	r0, pc, r2
   1bb54:      	mov	r2, #1360
   1bb58:      	add	r1, pc, r3
   1bb5c:      	bl	0x1ea54 <npe_abort>     @ imm = #0x2ef0
   1bb60:      	mov	r0, #1
   1bb64:      	pop	{r4, r5, r6, pc}
   1bb68:      	mov	r0, r4
   1bb6c:      	pop	{r4, r5, r6, pc}
   1bb70:      	ldr	r0, [pc, #0x18]         @ 0x1bb90 <wlxs_surface_post_frame+0x1b8>
   1bb74:      	mov	r2, #1360
   1bb78:      	ldr	r1, [pc, #0x14]         @ 0x1bb94 <wlxs_surface_post_frame+0x1bc>
   1bb7c:      	add	r0, pc, r0
   1bb80:      	add	r1, pc, r1
   1bb84:      	bl	0x1ea54 <npe_abort>     @ imm = #0x2ec8
   1bb88:      	andeq	r6, r0, r0, lsr #10
   1bb8c:      	andeq	r6, r0, r12, lsr #10
   1bb90:      	andeq	r6, r0, r12, asr r8
   1bb94:      	andeq	r6, r0, r4, lsl #10
   1bb98:      	push	{r3, r4, r5, lr}
   1bb9c:      	mov	r5, r0
   1bba0:      	ldr	r0, [r0, #0x4]
   1bba4:      	bl	0xe554 <_start+0x1638>  @ imm = #-0xd658
   1bba8:      	ldr	r3, [r5, #0x4]
   1bbac:      	cmp	r3, #0
   1bbb0:      	mov	r4, r0
   1bbb4:      	beq	0x1bc38 <wlxs_surface_post_frame+0x260> @ imm = #0x7c
   1bbb8:      	mov	r0, r5
   1bbbc:      	mov	r1, #0
   1bbc0:      	bl	0x19470 <wlxs_shell_install_plugin+0x1c4> @ imm = #-0x2758
   1bbc4:      	ldr	r0, [r5, #0x4]
   1bbc8:      	ldr	r12, [r0, #0x14]
   1bbcc:      	cmp	r12, #0
   1bbd0:      	addne	r0, r0, #16
   1bbd4:      	bne	0x1bbf8 <wlxs_surface_post_frame+0x220> @ imm = #0x1c
   1bbd8:      	b	0x1bc20 <wlxs_surface_post_frame+0x248> @ imm = #0x40
   1bbdc:      	ldr	r1, [r12, #0x28]
   1bbe0:      	ldr	r2, [r5, #0xe8]
   1bbe4:      	cmp	r1, r2
   1bbe8:      	moveq	r4, r12
   1bbec:      	ldr	r12, [r12, #0x4]
   1bbf0:      	cmp	r12, #0
   1bbf4:      	beq	0x1bc08 <wlxs_surface_post_frame+0x230> @ imm = #0xc
   1bbf8:      	cmp	r12, r0
   1bbfc:      	bne	0x1bbdc <wlxs_surface_post_frame+0x204> @ imm = #-0x28
   1bc00:      	mov	r0, r4
   1bc04:      	pop	{r3, r4, r5, pc}
   1bc08:      	ldr	r4, [pc, #0x4c]         @ 0x1bc5c <wlxs_surface_post_frame+0x284>
   1bc0c:      	movw	r2, #0x56d
   1bc10:      	ldr	r5, [pc, #0x48]         @ 0x1bc60 <wlxs_surface_post_frame+0x288>
   1bc14:      	add	r0, pc, r4
   1bc18:      	add	r1, pc, r5
   1bc1c:      	bl	0x1ea54 <npe_abort>     @ imm = #0x2e30
   1bc20:      	ldr	lr, [pc, #0x3c]         @ 0x1bc64 <wlxs_surface_post_frame+0x28c>
   1bc24:      	movw	r2, #0x56d
   1bc28:      	ldr	r3, [pc, #0x38]         @ 0x1bc68 <wlxs_surface_post_frame+0x290>
   1bc2c:      	add	r0, pc, lr
   1bc30:      	add	r1, pc, r3
   1bc34:      	bl	0x1ea54 <npe_abort>     @ imm = #0x2e18
   1bc38:      	ldr	r0, [pc, #0x2c]         @ 0x1bc6c <wlxs_surface_post_frame+0x294>
   1bc3c:      	movw	r2, #0x569
   1bc40:      	ldr	r12, [pc, #0x28]        @ 0x1bc70 <wlxs_surface_post_frame+0x298>
   1bc44:      	ldr	r4, [pc, #0x28]         @ 0x1bc74 <wlxs_surface_post_frame+0x29c>
   1bc48:      	add	r1, pc, r0
   1bc4c:      	add	r3, r1, #456
   1bc50:      	add	r0, pc, r12
   1bc54:      	add	r1, pc, r4
   1bc58:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xf598
   1bc5c:      	andeq	r3, r0, r4, lsr #23
   1bc60:      	andeq	r6, r0, r12, ror #8
   1bc64:      	andeq	r6, r0, r4, ror #8
   1bc68:      	andeq	r6, r0, r4, asr r4
   1bc6c:      	andeq	r6, r0, r8, lsr #4
   1bc70:      	andeq	r6, r0, r4, lsl #2
   1bc74:      	andeq	r6, r0, r0, lsr r4
   1bc78:      	push	{r4, r5, r6, lr}
   1bc7c:      	subs	r4, r0, #0
   1bc80:      	mov	r6, r1
   1bc84:      	beq	0x1bd00 <wlxs_surface_post_frame+0x328> @ imm = #0x74
   1bc88:      	mov	r5, #0
   1bc8c:      	str	r1, [r4, #0x4]
   1bc90:      	add	r0, r4, #8
   1bc94:      	str	r5, [r4, #0xe0]
   1bc98:      	str	r5, [r4]
   1bc9c:      	str	r5, [r4, #0x14]
   1bca0:      	bl	0xc968 <wl_array_init@plt> @ imm = #-0xf340
   1bca4:      	add	r0, r4, #24
   1bca8:      	bl	0xc590 <wl_list_init@plt> @ imm = #-0xf720
   1bcac:      	add	r0, r4, #60
   1bcb0:      	str	r5, [r4, #0x28]
   1bcb4:      	bl	0xc590 <wl_list_init@plt> @ imm = #-0xf72c
   1bcb8:      	add	r0, r4, #80
   1bcbc:      	bl	0x19cd0 <wlxs_shell_install_plugin+0xa24> @ imm = #-0x1ff4
   1bcc0:      	add	r0, r4, #152
   1bcc4:      	bl	0x19cd0 <wlxs_shell_install_plugin+0xa24> @ imm = #-0x1ffc
   1bcc8:      	add	r0, r4, #68
   1bccc:      	bl	0x1737c <wlxs_region_init> @ imm = #-0x4958
   1bcd0:      	add	r0, r4, #44
   1bcd4:      	str	r5, [r4, #0x20]
   1bcd8:      	str	r5, [r4, #0x24]
   1bcdc:      	bl	0xc590 <wl_list_init@plt> @ imm = #-0xf754
   1bce0:      	add	r0, r4, #52
   1bce4:      	bl	0xc590 <wl_list_init@plt> @ imm = #-0xf75c
   1bce8:      	ldr	r3, [r6, #0x30]
   1bcec:      	str	r5, [r4, #0x28]
   1bcf0:      	str	r5, [r4, #0xe4]
   1bcf4:      	strb	r5, [r4, #0xec]
   1bcf8:      	str	r3, [r4, #0xe0]
   1bcfc:      	pop	{r4, r5, r6, pc}
   1bd00:      	ldr	r0, [pc, #0x1c]         @ 0x1bd24 <wlxs_surface_post_frame+0x34c>
   1bd04:      	movw	r2, #0x57a
   1bd08:      	ldr	r4, [pc, #0x18]         @ 0x1bd28 <wlxs_surface_post_frame+0x350>
   1bd0c:      	ldr	r5, [pc, #0x18]         @ 0x1bd2c <wlxs_surface_post_frame+0x354>
   1bd10:      	add	r1, pc, r0
   1bd14:      	add	r3, r1, #480
   1bd18:      	add	r0, pc, r4
   1bd1c:      	add	r1, pc, r5
   1bd20:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xf660
   1bd24:      	andeq	r6, r0, r0, ror #2
   1bd28:      	andeq	r5, r0, r4, lsr #5
   1bd2c:      	andeq	r6, r0, r8, ror #6
   1bd30:      	ldr	r0, [pc, #0x8]          @ 0x1bd40 <wlxs_surface_post_frame+0x368>
   1bd34:      	add	r1, pc, r0
   1bd38:      	add	r0, r1, #24
   1bd3c:      	bx	lr
   1bd40:      	muleq	r0, r4, r11
   1bd44:      	ldr	r12, [pc, #0x20]        @ 0x1bd6c <wlxs_surface_post_frame+0x394>
   1bd48:      	mov	r3, r0
   1bd4c:      	str	r1, [r3]
   1bd50:      	mov	r0, r1
   1bd54:      	add	r12, pc, r12
   1bd58:      	mov	r2, r3
   1bd5c:      	add	r1, r12, #24
   1bd60:      	ldr	r12, [pc, #0x8]         @ 0x1bd70 <wlxs_surface_post_frame+0x398>
   1bd64:      	add	r3, pc, r12
   1bd68:      	b	0xc74c <wl_resource_set_implementation@plt> @ imm = #-0xf624
   1bd6c:      	andeq	pc, r0, r4, ror r11
   1bd70:      	andeq	r0, r0, r12, ror #5
   1bd74:      	push	{r3, r4, r5, r6, r7, lr}
   1bd78:      	subs	r6, r0, #0
   1bd7c:      	beq	0x1bfa0 <wlxs_surface_post_frame+0x5c8> @ imm = #0x21c
   1bd80:      	bl	0x1a93c <wlxs_surface_damage+0x1a8> @ imm = #-0x144c
   1bd84:      	ldr	r3, [r6, #0x1c]
   1bd88:      	cmp	r3, #0
   1bd8c:      	beq	0x1bf88 <wlxs_surface_post_frame+0x5b0> @ imm = #0x1f4
   1bd90:      	ldr	r4, [r3, #0x4]
   1bd94:      	sub	r5, r3, #4
   1bd98:      	cmp	r4, #0
   1bd9c:      	beq	0x1bf70 <wlxs_surface_post_frame+0x598> @ imm = #0x1cc
   1bda0:      	add	r7, r6, #24
   1bda4:      	sub	r4, r4, #4
   1bda8:      	cmp	r7, r3
   1bdac:      	bne	0x1bdbc <wlxs_surface_post_frame+0x3e4> @ imm = #0x8
   1bdb0:      	b	0x1bde8 <wlxs_surface_post_frame+0x410> @ imm = #0x30
   1bdb4:      	mov	r5, r4
   1bdb8:      	mov	r4, r1
   1bdbc:      	mov	r0, r5
   1bdc0:      	bl	0x1cd24 <wlxs_view_damage> @ imm = #0xf5c
   1bdc4:      	mov	r0, r5
   1bdc8:      	bl	0x1c424 <wlxs_view_destroy> @ imm = #0x654
   1bdcc:      	ldr	r0, [r4, #0x8]
   1bdd0:      	cmp	r0, #0
   1bdd4:      	beq	0x1bf28 <wlxs_surface_post_frame+0x550> @ imm = #0x14c
   1bdd8:      	add	r2, r4, #4
   1bddc:      	sub	r1, r0, #4
   1bde0:      	cmp	r7, r2
   1bde4:      	bne	0x1bdb4 <wlxs_surface_post_frame+0x3dc> @ imm = #-0x38
   1bde8:      	ldr	r0, [r6]
   1bdec:      	cmp	r0, #0
   1bdf0:      	beq	0x1bdfc <wlxs_surface_post_frame+0x424> @ imm = #0x4
   1bdf4:      	mov	r1, #0
   1bdf8:      	bl	0xca94 <wl_resource_set_user_data@plt> @ imm = #-0xf36c
   1bdfc:      	ldr	r5, [r6, #0x8]
   1be00:      	lsrs	r12, r5, #2
   1be04:      	beq	0x1be3c <wlxs_surface_post_frame+0x464> @ imm = #0x30
   1be08:      	sub	r5, r12, #1
   1be0c:      	lsl	r4, r5, #2
   1be10:      	b	0x1be18 <wlxs_surface_post_frame+0x440> @ imm = #0x0
   1be14:      	sub	r5, r5, #1
   1be18:      	ldr	lr, [r6, #0x10]
   1be1c:      	ldr	r3, [lr, r4]
   1be20:      	cmp	r3, #0
   1be24:      	beq	0x1be30 <wlxs_surface_post_frame+0x458> @ imm = #0x4
   1be28:      	ldr	r0, [r3, #0xc]
   1be2c:      	bl	0x1a93c <wlxs_surface_damage+0x1a8> @ imm = #-0x14f8
   1be30:      	cmp	r5, #0
   1be34:      	sub	r4, r4, #4
   1be38:      	bne	0x1be14 <wlxs_surface_post_frame+0x43c> @ imm = #-0x2c
   1be3c:      	add	r0, r6, #8
   1be40:      	bl	0xc65c <wl_array_release@plt> @ imm = #-0xf7ec
   1be44:      	ldr	r4, [r6, #0x30]
   1be48:      	cmp	r4, #0
   1be4c:      	beq	0x1bff4 <wlxs_surface_post_frame+0x61c> @ imm = #0x1a0
   1be50:      	ldr	r5, [r4, #0x4]
   1be54:      	cmp	r5, #0
   1be58:      	addne	r7, r6, #44
   1be5c:      	bne	0x1be88 <wlxs_surface_post_frame+0x4b0> @ imm = #0x24
   1be60:      	b	0x1bfdc <wlxs_surface_post_frame+0x604> @ imm = #0x174
   1be64:      	mov	r0, r4
   1be68:      	bl	0xc6d4 <wl_list_remove@plt> @ imm = #-0xf79c
   1be6c:      	mov	r0, r4
   1be70:      	bl	0xc590 <wl_list_init@plt> @ imm = #-0xf8e8
   1be74:      	ldr	r3, [r5, #0x4]
   1be78:      	cmp	r3, #0
   1be7c:      	beq	0x1bf58 <wlxs_surface_post_frame+0x580> @ imm = #0xd4
   1be80:      	mov	r4, r5
   1be84:      	mov	r5, r3
   1be88:      	cmp	r4, r7
   1be8c:      	bne	0x1be64 <wlxs_surface_post_frame+0x48c> @ imm = #-0x30
   1be90:      	ldr	r0, [r6, #0x28]
   1be94:      	cmp	r0, #0
   1be98:      	beq	0x1beb0 <wlxs_surface_post_frame+0x4d8> @ imm = #0x10
   1be9c:      	bl	0x14bc0 <wlxs_buffer_unref> @ imm = #-0x72e4
   1bea0:      	mov	r7, #0
   1bea4:      	str	r7, [r6, #0x28]
   1bea8:      	str	r7, [r6, #0x20]
   1beac:      	str	r7, [r6, #0x24]
   1beb0:      	ldr	r0, [r6, #0x40]
   1beb4:      	cmp	r0, #0
   1beb8:      	beq	0x1bfc4 <wlxs_surface_post_frame+0x5ec> @ imm = #0x104
   1bebc:      	add	r5, r6, #60
   1bec0:      	ldr	r4, [r0, #0x4]
   1bec4:      	cmp	r0, r5
   1bec8:      	bne	0x1bed8 <wlxs_surface_post_frame+0x500> @ imm = #0x8
   1becc:      	b	0x1bef4 <wlxs_surface_post_frame+0x51c> @ imm = #0x20
   1bed0:      	mov	r0, r4
   1bed4:      	mov	r4, r2
   1bed8:      	bl	0xc830 <wl_resource_from_link@plt> @ imm = #-0xf6b0
   1bedc:      	bl	0xc614 <wl_resource_destroy@plt> @ imm = #-0xf8d0
   1bee0:      	cmp	r4, #0
   1bee4:      	beq	0x1bf40 <wlxs_surface_post_frame+0x568> @ imm = #0x54
   1bee8:      	cmp	r5, r4
   1beec:      	ldr	r2, [r4, #0x4]
   1bef0:      	bne	0x1bed0 <wlxs_surface_post_frame+0x4f8> @ imm = #-0x28
   1bef4:      	add	r0, r6, #68
   1bef8:      	bl	0x173c0 <wlxs_region_fini> @ imm = #-0x4b40
   1befc:      	add	r0, r6, #80
   1bf00:      	mov	r1, #0
   1bf04:      	bl	0x19be8 <wlxs_shell_install_plugin+0x93c> @ imm = #-0x2324
   1bf08:      	add	r0, r6, #152
   1bf0c:      	mov	r1, #1
   1bf10:      	bl	0x19be8 <wlxs_shell_install_plugin+0x93c> @ imm = #-0x2330
   1bf14:      	mov	r0, r6
   1bf18:      	bl	0x1a014 <wlxs_shell_install_plugin+0xd68> @ imm = #-0x1f0c
   1bf1c:      	mov	r0, r6
   1bf20:      	pop	{r3, r4, r5, r6, r7, lr}
   1bf24:      	b	0x1a014 <wlxs_shell_install_plugin+0xd68> @ imm = #-0x1f18
   1bf28:      	ldr	r7, [pc, #0xdc]         @ 0x1c00c <wlxs_surface_post_frame+0x634>
   1bf2c:      	movw	r2, #0x5ab
   1bf30:      	ldr	r3, [pc, #0xd8]         @ 0x1c010 <wlxs_surface_post_frame+0x638>
   1bf34:      	add	r0, pc, r7
   1bf38:      	add	r1, pc, r3
   1bf3c:      	bl	0x1ea54 <npe_abort>     @ imm = #0x2b10
   1bf40:      	ldr	r6, [pc, #0xcc]         @ 0x1c014 <wlxs_surface_post_frame+0x63c>
   1bf44:      	mov	r2, #1488
   1bf48:      	ldr	r1, [pc, #0xc8]         @ 0x1c018 <wlxs_surface_post_frame+0x640>
   1bf4c:      	add	r0, pc, r6
   1bf50:      	add	r1, pc, r1
   1bf54:      	bl	0x1ea54 <npe_abort>     @ imm = #0x2af8
   1bf58:      	ldr	lr, [pc, #0xbc]         @ 0x1c01c <wlxs_surface_post_frame+0x644>
   1bf5c:      	movw	r2, #0x5c5
   1bf60:      	ldr	r1, [pc, #0xb8]         @ 0x1c020 <wlxs_surface_post_frame+0x648>
   1bf64:      	add	r0, pc, lr
   1bf68:      	add	r1, pc, r1
   1bf6c:      	bl	0x1ea54 <npe_abort>     @ imm = #0x2ae0
   1bf70:      	ldr	lr, [pc, #0xac]         @ 0x1c024 <wlxs_surface_post_frame+0x64c>
   1bf74:      	movw	r2, #0x5ab
   1bf78:      	ldr	r1, [pc, #0xa8]         @ 0x1c028 <wlxs_surface_post_frame+0x650>
   1bf7c:      	add	r0, pc, lr
   1bf80:      	add	r1, pc, r1
   1bf84:      	bl	0x1ea54 <npe_abort>     @ imm = #0x2ac8
   1bf88:      	ldr	r2, [pc, #0x9c]         @ 0x1c02c <wlxs_surface_post_frame+0x654>
   1bf8c:      	ldr	r12, [pc, #0x9c]        @ 0x1c030 <wlxs_surface_post_frame+0x658>
   1bf90:      	add	r0, pc, r2
   1bf94:      	movw	r2, #0x5ab
   1bf98:      	add	r1, pc, r12
   1bf9c:      	bl	0x1ea54 <npe_abort>     @ imm = #0x2ab0
   1bfa0:      	ldr	r0, [pc, #0x8c]         @ 0x1c034 <wlxs_surface_post_frame+0x65c>
   1bfa4:      	movw	r2, #0x5a1
   1bfa8:      	ldr	r5, [pc, #0x88]         @ 0x1c038 <wlxs_surface_post_frame+0x660>
   1bfac:      	ldr	r4, [pc, #0x88]         @ 0x1c03c <wlxs_surface_post_frame+0x664>
   1bfb0:      	add	r6, pc, r0
   1bfb4:      	add	r3, r6, #496
   1bfb8:      	add	r0, pc, r5
   1bfbc:      	add	r1, pc, r4
   1bfc0:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xf900
   1bfc4:      	ldr	r0, [pc, #0x74]         @ 0x1c040 <wlxs_surface_post_frame+0x668>
   1bfc8:      	mov	r2, #1488
   1bfcc:      	ldr	r12, [pc, #0x70]        @ 0x1c044 <wlxs_surface_post_frame+0x66c>
   1bfd0:      	add	r0, pc, r0
   1bfd4:      	add	r1, pc, r12
   1bfd8:      	bl	0x1ea54 <npe_abort>     @ imm = #0x2a74
   1bfdc:      	ldr	r2, [pc, #0x64]         @ 0x1c048 <wlxs_surface_post_frame+0x670>
   1bfe0:      	ldr	r12, [pc, #0x64]        @ 0x1c04c <wlxs_surface_post_frame+0x674>
   1bfe4:      	add	r0, pc, r2
   1bfe8:      	movw	r2, #0x5c5
   1bfec:      	add	r1, pc, r12
   1bff0:      	bl	0x1ea54 <npe_abort>     @ imm = #0x2a5c
   1bff4:      	ldr	r0, [pc, #0x54]         @ 0x1c050 <wlxs_surface_post_frame+0x678>
   1bff8:      	movw	r2, #0x5c5
   1bffc:      	ldr	r6, [pc, #0x50]         @ 0x1c054 <wlxs_surface_post_frame+0x67c>
   1c000:      	add	r0, pc, r0
   1c004:      	add	r1, pc, r6
   1c008:      	bl	0x1ea54 <npe_abort>     @ imm = #0x2a44
   1c00c:      	andeq	r6, r0, r4, lsl #3
   1c010:      	andeq	r6, r0, r12, asr #2
   1c014:      	muleq	r0, r0, r1
   1c018:      	andeq	r6, r0, r4, lsr r1
   1c01c:      	andeq	r6, r0, r8, ror #9
   1c020:      	andeq	r6, r0, r12, lsl r1
   1c024:      	andeq	r6, r0, r4, ror r4
   1c028:      	andeq	r6, r0, r4, lsl #2
   1c02c:      	ldrdeq	r6, r7, [r0], -r12
   1c030:      	andeq	r6, r0, r12, ror #1
   1c034:      	andeq	r5, r0, r0, asr #29
   1c038:      	andeq	r5, r0, r4
   1c03c:      	andeq	r6, r0, r8, asr #1
   1c040:      	strdeq	r4, r5, [r0], -r4
   1c044:      	strheq	r6, [r0], -r0
   1c048:      	andeq	r6, r0, r8, asr r4
   1c04c:      	muleq	r0, r8, r0
   1c050:      	andeq	r6, r0, r12, lsl #8
   1c054:      	andeq	r6, r0, r0, lsl #1
   1c058:      	push	{r4, lr}
   1c05c:      	bl	0xc674 <wl_resource_get_user_data@plt> @ imm = #-0xf9f0
   1c060:      	mov	r4, r0
   1c064:      	bl	0x1a794 <wlxs_surface_damage> @ imm = #-0x18d8
   1c068:      	mov	r0, r4
   1c06c:      	bl	0x1bd74 <wlxs_surface_post_frame+0x39c> @ imm = #-0x300
   1c070:      	mov	r0, r4
   1c074:      	pop	{r4, lr}
   1c078:      	b	0xc728 <free@plt>       @ imm = #-0xf958
   1c07c:      	andeq	r0, r0, r0
   1c080:      	ldr	r3, [r2]
   1c084:      	vldr	d16, [pc, #172]         @ 0x1c138 <wlxs_surface_post_frame+0x760>
   1c088:      	push	{r4, r5, r6, r7}
   1c08c:      	vldr	d21, [r0, #40]
   1c090:      	mov	r5, #0
   1c094:      	vldr	d26, [r0, #16]
   1c098:      	movt	r5, #0x42b8
   1c09c:      	mov	r4, #0
   1c0a0:      	adds	r6, r4, r3
   1c0a4:      	vldr	d27, [r0, #64]
   1c0a8:      	adc	r7, r5, r3, asr #31
   1c0ac:      	vmov.f64	d2, #1.000000e+00
   1c0b0:      	vldr	d18, [r0, #24]
   1c0b4:      	vldr	d17, [r0, #32]
   1c0b8:      	vmov	d20, r6, r7
   1c0bc:      	mov	r6, r1
   1c0c0:      	ldr	r1, [r1]
   1c0c4:      	vldr	d25, [r0]
   1c0c8:      	vldr	d24, [r0, #8]
   1c0cc:      	vldr	d23, [r0, #48]
   1c0d0:      	adds	r4, r4, r1
   1c0d4:      	vldr	d22, [r0, #56]
   1c0d8:      	adc	r5, r5, r1, asr #31
   1c0dc:      	vmov	d28, r4, r5
   1c0e0:      	vsub.f64	d0, d20, d16
   1c0e4:      	vmul.f64	d1, d0, d21
   1c0e8:      	vsub.f64	d19, d28, d16
   1c0ec:      	vmla.f64	d1, d19, d26
   1c0f0:      	vadd.f64	d3, d1, d27
   1c0f4:      	vdiv.f64	d3, d2, d3
   1c0f8:      	vmul.f64	d4, d0, d18
   1c0fc:      	vmul.f64	d5, d0, d17
   1c100:      	vmla.f64	d4, d19, d25
   1c104:      	vmla.f64	d5, d19, d24
   1c108:      	vadd.f64	d6, d4, d23
   1c10c:      	vadd.f64	d7, d5, d22
   1c110:      	vmov.f64	d29, d16
   1c114:      	vmov.f64	d30, d16
   1c118:      	vmla.f64	d29, d6, d3
   1c11c:      	vmla.f64	d30, d7, d3
   1c120:      	vmov	r4, r5, d29
   1c124:      	str	r4, [r6]
   1c128:      	pop	{r4, r5, r6, r7}
   1c12c:      	vmov	r0, r1, d30
   1c130:      	str	r0, [r2]
   1c134:      	bx	lr
   1c138:      	andeq	r0, r0, r0
   1c13c:      	adcsmi	r0, r8, #0

0001c140 <wlxs_surface_add_view>:
   1c140:      	push	{r4, r5, r6, lr}
   1c144:      	mov	r1, #280
   1c148:      	mov	r5, r0
   1c14c:      	mov	r0, #1
   1c150:      	bl	0xc62c <calloc@plt>     @ imm = #-0xfb2c
   1c154:      	subs	r4, r0, #0
   1c158:      	beq	0x1c1d8 <wlxs_surface_add_view+0x98> @ imm = #0x78
   1c15c:      	mov	r0, r4
   1c160:      	ldr	r6, [r5, #0x4]
   1c164:      	str	r5, [r0], #12
   1c168:      	bl	0xc590 <wl_list_init@plt> @ imm = #-0xfbe0
   1c16c:      	ldr	r0, [r5, #0x18]
   1c170:      	add	r1, r4, #4
   1c174:      	bl	0xc86c <wl_list_insert@plt> @ imm = #-0xf910
   1c178:      	add	r0, r4, #20
   1c17c:      	bl	0xc590 <wl_list_init@plt> @ imm = #-0xfbf4
   1c180:      	cmp	r6, #0
   1c184:      	moveq	r3, #255
   1c188:      	beq	0x1c19c <wlxs_surface_add_view+0x5c> @ imm = #0xc
   1c18c:      	ldrb	r3, [r6, #0x9c]
   1c190:      	cmp	r3, #0
   1c194:      	moveq	r3, #255
   1c198:      	movne	r3, #0
   1c19c:      	mov	r1, #0
   1c1a0:      	mov	r2, #3
   1c1a4:      	add	r0, r4, #260
   1c1a8:      	str	r3, [r4, #0xf0]
   1c1ac:      	str	r1, [r4, #0x20]
   1c1b0:      	str	r1, [r4, #0x24]
   1c1b4:      	str	r1, [r4, #0x28]
   1c1b8:      	str	r1, [r4, #0x2c]
   1c1bc:      	str	r1, [r4, #0x30]
   1c1c0:      	str	r1, [r4, #0x34]
   1c1c4:      	str	r1, [r4, #0xf4]
   1c1c8:      	str	r2, [r4, #0x58]
   1c1cc:      	bl	0x1737c <wlxs_region_init> @ imm = #-0x4e58
   1c1d0:      	add	r0, r4, #248
   1c1d4:      	bl	0x1737c <wlxs_region_init> @ imm = #-0x4e60
   1c1d8:      	mov	r0, r4
   1c1dc:      	pop	{r4, r5, r6, pc}
   1c1e0:      	ldr	r3, [r0, #0x58]
   1c1e4:      	orr	r1, r3, #2
   1c1e8:      	str	r1, [r0, #0x58]
   1c1ec:      	bx	lr
   1c1f0:      	subs	r12, r1, #0
   1c1f4:      	push	{r4, lr}
   1c1f8:      	sub	sp, sp, #8
   1c1fc:      	beq	0x1c2c8 <wlxs_surface_add_view+0x188> @ imm = #0xc4
   1c200:      	ldr	r3, [r0, #0x20]
   1c204:      	cmp	r3, #0
   1c208:      	bne	0x1c23c <wlxs_surface_add_view+0xfc> @ imm = #0x2c
   1c20c:      	ldr	r1, [r12]
   1c210:      	ldr	r2, [r12, #0x8]
   1c214:      	cmp	r1, r2
   1c218:      	movge	r0, r3
   1c21c:      	bge	0x1c234 <wlxs_surface_add_view+0xf4> @ imm = #0x10
   1c220:      	ldr	r0, [r12, #0x4]
   1c224:      	ldr	r4, [r12, #0xc]
   1c228:      	cmp	r0, r4
   1c22c:      	movge	r0, #0
   1c230:      	movlt	r0, #1
   1c234:      	add	sp, sp, #8
   1c238:      	pop	{r4, pc}
   1c23c:      	ldr	lr, [r0, #0x24]
   1c240:      	ldr	r2, [r0, #0x28]
   1c244:      	cmp	lr, #0
   1c248:      	ldr	r4, [r0, #0x2c]
   1c24c:      	suble	lr, lr, #255
   1c250:      	add	r3, lr, #255
   1c254:      	cmp	lr, #0
   1c258:      	movlt	lr, r3
   1c25c:      	cmp	r2, #0
   1c260:      	suble	r2, r2, #255
   1c264:      	asr	r1, lr, #8
   1c268:      	cmp	r2, #0
   1c26c:      	add	lr, r2, #255
   1c270:      	movlt	r2, lr
   1c274:      	cmp	r4, #0
   1c278:      	addgt	r4, r4, #255
   1c27c:      	ldr	lr, [r0, #0x30]
   1c280:      	cmp	r4, #0
   1c284:      	add	r0, r4, #255
   1c288:      	asr	r2, r2, #8
   1c28c:      	movlt	r4, r0
   1c290:      	cmp	lr, #0
   1c294:      	addgt	lr, lr, #255
   1c298:      	asr	r3, r4, #8
   1c29c:      	cmp	lr, #0
   1c2a0:      	add	r4, lr, #255
   1c2a4:      	mov	r0, r12
   1c2a8:      	movlt	lr, r4
   1c2ac:      	asr	r12, lr, #8
   1c2b0:      	str	r12, [sp]
   1c2b4:      	bl	0x1721c <wlxs_rect_intersect> @ imm = #-0x50a0
   1c2b8:      	adds	r0, r0, #0
   1c2bc:      	movne	r0, #1
   1c2c0:      	add	sp, sp, #8
   1c2c4:      	pop	{r4, pc}
   1c2c8:      	ldr	r1, [pc, #0x18]         @ 0x1c2e8 <wlxs_surface_add_view+0x1a8>
   1c2cc:      	movw	r2, #0x111
   1c2d0:      	ldr	r3, [pc, #0x14]         @ 0x1c2ec <wlxs_surface_add_view+0x1ac>
   1c2d4:      	ldr	lr, [pc, #0x14]         @ 0x1c2f0 <wlxs_surface_add_view+0x1b0>
   1c2d8:      	add	r0, pc, r1
   1c2dc:      	add	r1, pc, r3
   1c2e0:      	add	r3, pc, lr
   1c2e4:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xfc24
   1c2e8:      	andeq	r5, r0, r8, asr #17
   1c2ec:      	strheq	r6, [r0], -r12
   1c2f0:      	andeq	r6, r0, r12, ror r1

0001c2f4 <wlxs_view_set_id>:
   1c2f4:      	push	{r3, r4, r5, lr}
   1c2f8:      	subs	r4, r0, #0
   1c2fc:      	mov	r5, r1
   1c300:      	beq	0x1c394 <wlxs_view_set_id+0xa0> @ imm = #0x8c
   1c304:      	ldr	r3, [r4]
   1c308:      	cmp	r3, #0
   1c30c:      	beq	0x1c3b8 <wlxs_view_set_id+0xc4> @ imm = #0xa4
   1c310:      	ldr	r1, [pc, #0xc4]         @ 0x1c3dc <wlxs_view_set_id+0xe8>
   1c314:      	mov	r0, #3
   1c318:      	mov	r2, r5
   1c31c:      	ldr	r3, [r4, #0xf4]
   1c320:      	add	r1, pc, r1
   1c324:      	bl	0x1e8a0 <wlxs_log>      @ imm = #0x2574
   1c328:      	ldr	r0, [r4, #0xf4]
   1c32c:      	cmp	r0, #0
   1c330:      	beq	0x1c354 <wlxs_view_set_id+0x60> @ imm = #0x1c
   1c334:      	ldr	r2, [r4]
   1c338:      	ldr	r12, [r2, #0x4]
   1c33c:      	cmp	r12, #0
   1c340:      	beq	0x1c354 <wlxs_view_set_id+0x60> @ imm = #0xc
   1c344:      	mov	r0, r12
   1c348:      	mov	r1, r4
   1c34c:      	bl	0xf4b4 <wlxs_compositor_is_ignored_device+0x738> @ imm = #-0xcea0
   1c350:      	ldr	r0, [r4, #0xf4]
   1c354:      	bl	0xc728 <free@plt>       @ imm = #-0xfc34
   1c358:      	cmp	r5, #0
   1c35c:      	str	r5, [r4, #0xf4]
   1c360:      	popeq	{r3, r4, r5, pc}
   1c364:      	ldr	r0, [r4]
   1c368:      	ldr	r0, [r0, #0x4]
   1c36c:      	cmp	r0, #0
   1c370:      	popeq	{r3, r4, r5, pc}
   1c374:      	mov	r1, r5
   1c378:      	bl	0xf6bc <wlxs_compositor_get_views_table+0x104> @ imm = #-0xccc4
   1c37c:      	ldr	r5, [r4]
   1c380:      	mov	r1, r4
   1c384:      	strb	r0, [r4, #0x110]
   1c388:      	ldr	r0, [r5, #0x4]
   1c38c:      	pop	{r3, r4, r5, lr}
   1c390:      	b	0xf3f4 <wlxs_compositor_is_ignored_device+0x678> @ imm = #-0xcfa4
   1c394:      	ldr	r2, [pc, #0x44]         @ 0x1c3e0 <wlxs_view_set_id+0xec>
   1c398:      	ldr	r0, [pc, #0x44]         @ 0x1c3e4 <wlxs_view_set_id+0xf0>
   1c39c:      	ldr	r5, [pc, #0x44]         @ 0x1c3e8 <wlxs_view_set_id+0xf4>
   1c3a0:      	add	r12, pc, r2
   1c3a4:      	add	r0, pc, r0
   1c3a8:      	movw	r2, #0x1de
   1c3ac:      	add	r3, r12, #20
   1c3b0:      	add	r1, pc, r5
   1c3b4:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xfcf4
   1c3b8:      	ldr	r4, [pc, #0x2c]         @ 0x1c3ec <wlxs_view_set_id+0xf8>
   1c3bc:      	movw	r2, #0x1df
   1c3c0:      	ldr	r3, [pc, #0x28]         @ 0x1c3f0 <wlxs_view_set_id+0xfc>
   1c3c4:      	ldr	r1, [pc, #0x28]         @ 0x1c3f4 <wlxs_view_set_id+0x100>
   1c3c8:      	add	lr, pc, r4
   1c3cc:      	add	r0, pc, r3
   1c3d0:      	add	r3, lr, #20
   1c3d4:      	add	r1, pc, r1
   1c3d8:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0xfd18
   1c3dc:      	andeq	r6, r0, r0, lsl #5
   1c3e0:      	strheq	r6, [r0], -r12
   1c3e4:      	ldrdeq	r4, r5, [r0], -r4
   1c3e8:      	andeq	r6, r0, r8, ror #3
   1c3ec:      	muleq	r0, r4, r0
   1c3f0:      	strheq	r4, [r0], -r0
   1c3f4:      	andeq	r6, r0, r4, asr #3

0001c3f8 <wlxs_view_unmap>:
   1c3f8:      	push	{r4, lr}
   1c3fc:      	mov	r4, r0
   1c400:      	add	r0, r0, #12
   1c404:      	bl	0xc92c <wl_list_empty@plt> @ imm = #-0xfae0
   1c408:      	cmp	r0, #0
   1c40c:      	popne	{r4, pc}
   1c410:      	ldr	r3, [r4]
   1c414:      	mov	r1, r4
   1c418:      	pop	{r4, lr}
   1c41c:      	ldr	r0, [r3, #0x4]
   1c420:      	b	0x106f8 <wlxs_pick_surface+0x23c> @ imm = #-0xbd30

0001c424 <wlxs_view_destroy>:
   1c424:      	push	{r4, r5, r6, lr}
   1c428:      	add	r6, r0, #20
   1c42c:      	mov	r5, r0
   1c430:      	ldr	r0, [r0, #0x18]
   1c434:      	cmp	r6, r0
   1c438:      	ldr	r4, [r0, #0x4]
   1c43c:      	beq	0x1c45c <wlxs_view_destroy+0x38> @ imm = #0x18
   1c440:      	ldr	r3, [r0, #0x8]
   1c444:      	mov	r1, r5
   1c448:      	blx	r3
   1c44c:      	cmp	r6, r4
   1c450:      	mov	r0, r4
   1c454:      	ldr	r4, [r4, #0x4]
   1c458:      	bne	0x1c440 <wlxs_view_destroy+0x1c> @ imm = #-0x20
   1c45c:      	ldr	r0, [r5, #0xf4]
   1c460:      	cmp	r0, #0
   1c464:      	beq	0x1c480 <wlxs_view_destroy+0x5c> @ imm = #0x14
   1c468:      	ldr	r1, [r5]
   1c46c:      	ldr	r0, [r1, #0x4]
   1c470:      	cmp	r0, #0
   1c474:      	beq	0x1c480 <wlxs_view_destroy+0x5c> @ imm = #0x4
   1c478:      	mov	r1, r5
   1c47c:      	bl	0xf4b4 <wlxs_compositor_is_ignored_device+0x738> @ imm = #-0xcfd0
   1c480:      	mov	r0, r5
   1c484:      	bl	0x1c3f8 <wlxs_view_unmap> @ imm = #-0x94
   1c488:      	add	r0, r5, #4
   1c48c:      	bl	0xc6d4 <wl_list_remove@plt> @ imm = #-0xfdc0
   1c490:      	add	r0, r5, #260
   1c494:      	bl	0x173c0 <wlxs_region_fini> @ imm = #-0x50dc
   1c498:      	add	r0, r5, #248
   1c49c:      	bl	0x173c0 <wlxs_region_fini> @ imm = #-0x50e4
   1c4a0:      	ldr	r0, [r5, #0xf4]
   1c4a4:      	bl	0xc728 <free@plt>       @ imm = #-0xfd84
   1c4a8:      	mov	r0, r5
   1c4ac:      	pop	{r4, r5, r6, lr}
   1c4b0:      	b	0xc728 <free@plt>       @ imm = #-0xfd90

0001c4b4 <wlxs_view_get_src_width>:
   1c4b4:      	ldr	r3, [r0, #0x20]
   1c4b8:      	cmp	r3, #0
   1c4bc:      	ldreq	r2, [r0]
   1c4c0:      	ldreq	r3, [r0, #0x24]
   1c4c4:      	ldrne	r0, [r0, #0x2c]
   1c4c8:      	ldreq	r0, [r2, #0x20]
   1c4cc:      	rsbeq	r0, r3, r0, lsl #8
   1c4d0:      	bx	lr

0001c4d4 <wlxs_view_get_src_height>:
   1c4d4:      	ldr	r3, [r0, #0x20]
   1c4d8:      	cmp	r3, #0
   1c4dc:      	ldreq	r2, [r0]
   1c4e0:      	ldreq	r3, [r0, #0x28]
   1c4e4:      	ldrne	r0, [r0, #0x30]
   1c4e8:      	ldreq	r0, [r2, #0x24]
   1c4ec:      	rsbeq	r0, r3, r0, lsl #8
   1c4f0:      	bx	lr

0001c4f4 <wlxs_view_update_transform>:
   1c4f4:      	push	{r4, r5, r6, r7, r8, r9, lr}
   1c4f8:      	vpush	{d8, d9, d10, d11, d12, d13}
   1c4fc:      	subs	r6, r0, #0
   1c500:      	sub	sp, sp, #68
   1c504:      	beq	0x1c8c4 <wlxs_view_update_transform+0x3d0> @ imm = #0x3b8
   1c508:      	ldr	r3, [r6, #0x58]
   1c50c:      	tst	r3, #1
   1c510:      	beq	0x1c8b8 <wlxs_view_update_transform+0x3c4> @ imm = #0x3a0
   1c514:      	ldr	r2, [r6, #0x34]
   1c518:      	bic	r1, r3, #1
   1c51c:      	str	r1, [r6, #0x58]
   1c520:      	cmp	r2, #0
   1c524:      	beq	0x1c7ec <wlxs_view_update_transform+0x2f8> @ imm = #0x2c0
   1c528:      	ldr	r2, [r6, #0x24]
   1c52c:      	mov	r5, #0
   1c530:      	movt	r5, #0x42b8
   1c534:      	mov	r4, #0
   1c538:      	adds	r8, r4, r2
   1c53c:      	ldr	r1, [r6, #0x28]
   1c540:      	adc	r9, r5, r2, asr #31
   1c544:      	vldr	d11, [pc, #924]         @ 0x1c8e8 <wlxs_view_update_transform+0x3f4>
   1c548:      	add	r7, sp, #72
   1c54c:      	vmov	d9, r8, r9
   1c550:      	adds	r8, r4, r1
   1c554:      	adc	r9, r5, r1, asr #31
   1c558:      	bl	0x1c4b4 <wlxs_view_get_src_width> @ imm = #-0xac
   1c55c:      	vsub.f64	d9, d9, d11
   1c560:      	vmov	d10, r8, r9
   1c564:      	vsub.f64	d10, d10, d11
   1c568:      	adds	r2, r4, r0
   1c56c:      	adc	r3, r5, r0, asr #31
   1c570:      	mov	r0, r6
   1c574:      	vmov	d8, r2, r3
   1c578:      	bl	0x1c4d4 <wlxs_view_get_src_height> @ imm = #-0xac
   1c57c:      	mov	r2, r4
   1c580:      	mov	r3, r5
   1c584:      	vsub.f64	d8, d8, d11
   1c588:      	add	r12, sp, #8
   1c58c:      	mov	r1, r6
   1c590:      	vmov.f64	d3, d11
   1c594:      	adds	r4, r4, r0
   1c598:      	adc	r5, r5, r0, asr #31
   1c59c:      	vmov	d4, r4, r5
   1c5a0:      	vsub.f64	d24, d4, d11
   1c5a4:      	ldr	lr, [r1, #0x38]
   1c5a8:      	add	r1, r1, #8
   1c5ac:      	ldr	r0, [r1, #0x34]
   1c5b0:      	adds	r8, r2, lr
   1c5b4:      	adc	r9, r3, lr, asr #31
   1c5b8:      	adds	r4, r2, r0
   1c5bc:      	adc	r5, r3, r0, asr #31
   1c5c0:      	vmov	d5, r8, r9
   1c5c4:      	vmov	d6, r4, r5
   1c5c8:      	vsub.f64	d12, d6, d3
   1c5cc:      	vmov	r8, r9, d12
   1c5d0:      	vsub.f64	d7, d5, d3
   1c5d4:      	vstr	d7, [r12, #-8]
   1c5d8:      	strd	r8, r9, [r12], #16
   1c5dc:      	cmp	r12, r7
   1c5e0:      	bne	0x1c5a4 <wlxs_view_update_transform+0xb0> @ imm = #-0x44
   1c5e4:      	vldr	d18, [sp]
   1c5e8:      	vldr	d17, [sp, #8]
   1c5ec:      	vldr	d28, [sp, #56]
   1c5f0:      	vldr	d13, [sp, #16]
   1c5f4:      	vsub.f64	d5, d28, d17
   1c5f8:      	vldr	d4, [sp, #48]
   1c5fc:      	vldr	d12, [sp, #32]
   1c600:      	vldr	d11, [sp, #24]
   1c604:      	vldr	d31, [sp, #40]
   1c608:      	vsub.f64	d21, d13, d18
   1c60c:      	vmul.f64	d26, d21, d5
   1c610:      	vsub.f64	d19, d11, d17
   1c614:      	vsub.f64	d22, d12, d18
   1c618:      	vsub.f64	d29, d4, d18
   1c61c:      	vmul.f64	d27, d22, d5
   1c620:      	vnmls.f64	d26, d19, d29
   1c624:      	vsub.f64	d20, d31, d17
   1c628:      	vmov.f64	d16, #1.000000e+00
   1c62c:      	vnmls.f64	d27, d20, d29
   1c630:      	vsub.f64	d2, d11, d28
   1c634:      	vsub.f64	d1, d12, d4
   1c638:      	vdiv.f64	d7, d16, d26
   1c63c:      	vmul.f64	d23, d21, d20
   1c640:      	vmul.f64	d30, d2, d1
   1c644:      	vsub.f64	d0, d31, d28
   1c648:      	vsub.f64	d3, d13, d4
   1c64c:      	vnmls.f64	d23, d19, d22
   1c650:      	vdiv.f64	d6, d16, d27
   1c654:      	vnmls.f64	d30, d3, d0
   1c658:      	vdiv.f64	d25, d16, d23
   1c65c:      	vsub.f64	d31, d28, d31
   1c660:      	vdiv.f64	d28, d16, d30
   1c664:      	vsub.f64	d11, d31, d11
   1c668:      	vadd.f64	d27, d23, d27
   1c66c:      	vsub.f64	d4, d4, d12
   1c670:      	vmov.f64	d12, d16
   1c674:      	vadd.f64	d30, d11, d17
   1c678:      	vmls.f64	d12, d7, d27
   1c67c:      	vsub.f64	d13, d4, d13
   1c680:      	vsub.f64	d26, d26, d23
   1c684:      	vmul.f64	d3, d3, d30
   1c688:      	vmov.f64	d11, d16
   1c68c:      	vadd.f64	d31, d13, d18
   1c690:      	vmls.f64	d11, d6, d26
   1c694:      	vmul.f64	d23, d21, d12
   1c698:      	vmls.f64	d3, d2, d31
   1c69c:      	vmul.f64	d2, d1, d30
   1c6a0:      	vmul.f64	d13, d25, d23
   1c6a4:      	vmul.f64	d1, d20, d11
   1c6a8:      	vnmls.f64	d2, d0, d31
   1c6ac:      	vdiv.f64	d0, d16, d24
   1c6b0:      	vsub.f64	d27, d29, d22
   1c6b4:      	vmul.f64	d29, d28, d3
   1c6b8:      	vnmla.f64	d13, d27, d6
   1c6bc:      	vmul.f64	d26, d25, d1
   1c6c0:      	vstr	d13, [r6, #208]
   1c6c4:      	vdiv.f64	d31, d16, d8
   1c6c8:      	vsub.f64	d4, d5, d19
   1c6cc:      	vmul.f64	d28, d28, d2
   1c6d0:      	vmul.f64	d6, d18, d29
   1c6d4:      	vmul.f64	d30, d17, d29
   1c6d8:      	vadd.f64	d5, d29, d16
   1c6dc:      	vnmls.f64	d26, d7, d4
   1c6e0:      	vmul.f64	d3, d25, d11
   1c6e4:      	vstr	d26, [r6, #184]
   1c6e8:      	vmul.f64	d12, d25, d12
   1c6ec:      	vmla.f64	d6, d22, d5
   1c6f0:      	vmla.f64	d30, d5, d20
   1c6f4:      	vmul.f64	d7, d17, d13
   1c6f8:      	vmul.f64	d25, d18, d28
   1c6fc:      	vmul.f64	d23, d17, d28
   1c700:      	vadd.f64	d11, d28, d16
   1c704:      	vmul.f64	d2, d22, d3
   1c708:      	vnmul.f64	d1, d21, d12
   1c70c:      	vnmla.f64	d7, d26, d18
   1c710:      	vmla.f64	d25, d21, d11
   1c714:      	vmla.f64	d23, d11, d19
   1c718:      	vmul.f64	d4, d0, d30
   1c71c:      	vmul.f64	d27, d0, d6
   1c720:      	vstr	d4, [r6, #128]
   1c724:      	vnmul.f64	d11, d20, d3
   1c728:      	vstr	d27, [r6, #120]
   1c72c:      	vmul.f64	d12, d19, d12
   1c730:      	vmul.f64	d21, d17, d2
   1c734:      	vmul.f64	d22, d17, d1
   1c738:      	vneg.f64	d19, d10
   1c73c:      	vadd.f64	d20, d7, d16
   1c740:      	vmul.f64	d3, d31, d25
   1c744:      	vstr	d20, [r6, #232]
   1c748:      	vmul.f64	d5, d31, d23
   1c74c:      	vstr	d3, [r6, #96]
   1c750:      	vmul.f64	d6, d27, d19
   1c754:      	vstr	d5, [r6, #104]
   1c758:      	vmul.f64	d4, d4, d19
   1c75c:      	vmul.f64	d19, d29, d19
   1c760:      	vnmla.f64	d21, d11, d18
   1c764:      	vnmla.f64	d22, d12, d18
   1c768:      	vmul.f64	d25, d9, d26
   1c76c:      	vmul.f64	d30, d9, d20
   1c770:      	vmul.f64	d7, d10, d20
   1c774:      	vmul.f64	d26, d10, d26
   1c778:      	vmul.f64	d23, d9, d13
   1c77c:      	vmul.f64	d10, d10, d13
   1c780:      	vneg.f64	d9, d9
   1c784:      	vmla.f64	d19, d28, d9
   1c788:      	vmla.f64	d6, d3, d9
   1c78c:      	vmla.f64	d4, d5, d9
   1c790:      	vmla.f64	d30, d8, d21
   1c794:      	vmla.f64	d7, d24, d22
   1c798:      	vstr	d30, [r6, #216]
   1c79c:      	vmla.f64	d25, d8, d11
   1c7a0:      	vstr	d7, [r6, #224]
   1c7a4:      	vmla.f64	d26, d24, d12
   1c7a8:      	vstr	d25, [r6, #168]
   1c7ac:      	vmla.f64	d23, d8, d2
   1c7b0:      	vstr	d26, [r6, #176]
   1c7b4:      	vmla.f64	d10, d24, d1
   1c7b8:      	vstr	d23, [r6, #192]
   1c7bc:      	vmul.f64	d8, d29, d0
   1c7c0:      	vstr	d10, [r6, #200]
   1c7c4:      	vmul.f64	d24, d28, d31
   1c7c8:      	vstr	d8, [r6, #136]
   1c7cc:      	vadd.f64	d16, d19, d16
   1c7d0:      	vstr	d24, [r6, #112]
   1c7d4:      	vadd.f64	d18, d18, d6
   1c7d8:      	vstr	d16, [r6, #160]
   1c7dc:      	vadd.f64	d17, d17, d4
   1c7e0:      	vstr	d18, [r6, #144]
   1c7e4:      	vstr	d17, [r6, #152]
   1c7e8:      	b	0x1c898 <wlxs_view_update_transform+0x3a4> @ imm = #0xa8
   1c7ec:      	ldr	r8, [r6, #0x38]
   1c7f0:      	mov	lr, #0
   1c7f4:      	ldr	r9, [r6, #0x24]
   1c7f8:      	movt	lr, #0x42b8
   1c7fc:      	mov	r0, #0
   1c800:      	ldr	r7, [r6, #0x3c]
   1c804:      	rsb	r3, r9, r8
   1c808:      	ldr	r12, [r6, #0x28]
   1c80c:      	adds	r8, r0, r3
   1c810:      	vldr	d18, [pc, #208]         @ 0x1c8e8 <wlxs_view_update_transform+0x3f4>
   1c814:      	adc	r9, lr, r3, asr #31
   1c818:      	mov	r2, #0
   1c81c:      	mov	r3, #0
   1c820:      	mov	r4, #0
   1c824:      	vmov	d17, r8, r9
   1c828:      	rsb	r8, r12, r7
   1c82c:      	adds	r0, r0, r8
   1c830:      	mov	r5, #0
   1c834:      	adc	r1, lr, r8, asr #31
   1c838:      	vsub.f64	d0, d17, d18
   1c83c:      	movt	r5, #0x3ff0
   1c840:      	strd	r2, r3, [r6, #104]
   1c844:      	vmov	d19, r0, r1
   1c848:      	strd	r2, r3, [r6, #112]
   1c84c:      	strd	r2, r3, [r6, #120]
   1c850:      	strd	r2, r3, [r6, #136]
   1c854:      	strd	r2, r3, [r6, #176]
   1c858:      	strd	r2, r3, [r6, #184]
   1c85c:      	strd	r2, r3, [r6, #192]
   1c860:      	strd	r2, r3, [r6, #208]
   1c864:      	strd	r4, r5, [r6, #96]
   1c868:      	vsub.f64	d16, d19, d18
   1c86c:      	strd	r4, r5, [r6, #128]
   1c870:      	strd	r4, r5, [r6, #160]
   1c874:      	vstr	d0, [r6, #144]
   1c878:      	strd	r4, r5, [r6, #168]
   1c87c:      	strd	r4, r5, [r6, #200]
   1c880:      	strd	r4, r5, [r6, #232]
   1c884:      	vneg.f64	d1, d0
   1c888:      	vstr	d16, [r6, #152]
   1c88c:      	vneg.f64	d2, d16
   1c890:      	vstr	d1, [r6, #216]
   1c894:      	vstr	d2, [r6, #224]
   1c898:      	ldr	r9, [r6]
   1c89c:      	mov	r0, r6
   1c8a0:      	mov	r6, #1
   1c8a4:      	strb	r6, [r9, #0xec]
   1c8a8:      	add	sp, sp, #68
   1c8ac:      	vpop	{d8, d9, d10, d11, d12, d13}
   1c8b0:      	pop	{r4, r5, r6, r7, r8, r9, lr}
   1c8b4:      	b	0x1cd24 <wlxs_view_damage> @ imm = #0x468
   1c8b8:      	add	sp, sp, #68
   1c8bc:      	vpop	{d8, d9, d10, d11, d12, d13}
   1c8c0:      	pop	{r4, r5, r6, r7, r8, r9, pc}
   1c8c4:      	ldr	r4, [pc, #0x24]         @ 0x1c8f0 <wlxs_view_update_transform+0x3fc>
   1c8c8:      	movw	r2, #0x146
   1c8cc:      	ldr	r3, [pc, #0x20]         @ 0x1c8f4 <wlxs_view_update_transform+0x400>
   1c8d0:      	ldr	r12, [pc, #0x20]        @ 0x1c8f8 <wlxs_view_update_transform+0x404>
   1c8d4:      	add	r5, pc, r4
   1c8d8:      	add	r0, pc, r3
   1c8dc:      	add	r3, r5, #40
   1c8e0:      	add	r1, pc, r12
   1c8e4:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x10224
   1c8e8:      	andeq	r0, r0, r0
   1c8ec:      	adcsmi	r0, r8, #0
   1c8f0:      	andeq	r5, r0, r8, lsl #23
   1c8f4:      	andeq	r3, r0, r0, lsr #25
   1c8f8:      	strheq	r5, [r0], -r8

0001c8fc <wlxs_view_transform_to_local>:
   1c8fc:      	push	{r3, r4, r5, r6, r7, lr}
   1c900:      	subs	r6, r0, #0
   1c904:      	mov	r4, r1
   1c908:      	mov	r5, r2
   1c90c:      	beq	0x1c994 <wlxs_view_transform_to_local+0x98> @ imm = #0x80
   1c910:      	cmp	r2, #0
   1c914:      	cmpne	r1, #0
   1c918:      	movne	r7, #0
   1c91c:      	moveq	r7, #1
   1c920:      	beq	0x1c9b8 <wlxs_view_transform_to_local+0xbc> @ imm = #0x90
   1c924:      	bl	0x1c4f4 <wlxs_view_update_transform> @ imm = #-0x438
   1c928:      	add	r0, r6, #168
   1c92c:      	mov	r1, r4
   1c930:      	mov	r2, r5
   1c934:      	bl	0x1c080 <wlxs_surface_post_frame+0x6a8> @ imm = #-0x8bc
   1c938:      	ldr	r3, [r6, #0x20]
   1c93c:      	cmp	r3, #0
   1c940:      	moveq	r7, #1
   1c944:      	beq	0x1c98c <wlxs_view_transform_to_local+0x90> @ imm = #0x40
   1c948:      	ldr	lr, [r4]
   1c94c:      	ldr	r2, [r6, #0x24]
   1c950:      	cmp	r2, lr
   1c954:      	bgt	0x1c98c <wlxs_view_transform_to_local+0x90> @ imm = #0x30
   1c958:      	ldr	r1, [r5]
   1c95c:      	ldr	r0, [r6, #0x28]
   1c960:      	cmp	r0, r1
   1c964:      	bgt	0x1c98c <wlxs_view_transform_to_local+0x90> @ imm = #0x20
   1c968:      	ldr	r12, [r6, #0x2c]
   1c96c:      	add	r3, r2, r12
   1c970:      	cmp	lr, r3
   1c974:      	bge	0x1c98c <wlxs_view_transform_to_local+0x90> @ imm = #0x10
   1c978:      	ldr	r7, [r6, #0x30]
   1c97c:      	add	r7, r0, r7
   1c980:      	cmp	r1, r7
   1c984:      	movge	r7, #0
   1c988:      	movlt	r7, #1
   1c98c:      	mov	r0, r7
   1c990:      	pop	{r3, r4, r5, r6, r7, pc}
   1c994:      	ldr	r2, [pc, #0x40]         @ 0x1c9dc <wlxs_view_transform_to_local+0xe0>
   1c998:      	ldr	r0, [pc, #0x40]         @ 0x1c9e0 <wlxs_view_transform_to_local+0xe4>
   1c99c:      	ldr	r12, [pc, #0x40]        @ 0x1c9e4 <wlxs_view_transform_to_local+0xe8>
   1c9a0:      	add	r1, pc, r2
   1c9a4:      	add	r3, r1, #68
   1c9a8:      	mov	r2, #300
   1c9ac:      	add	r0, pc, r0
   1c9b0:      	add	r1, pc, r12
   1c9b4:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x102f4
   1c9b8:      	ldr	r4, [pc, #0x28]         @ 0x1c9e8 <wlxs_view_transform_to_local+0xec>
   1c9bc:      	movw	r2, #0x12d
   1c9c0:      	ldr	r6, [pc, #0x24]         @ 0x1c9ec <wlxs_view_transform_to_local+0xf0>
   1c9c4:      	ldr	lr, [pc, #0x24]         @ 0x1c9f0 <wlxs_view_transform_to_local+0xf4>
   1c9c8:      	add	r5, pc, r4
   1c9cc:      	add	r0, pc, r6
   1c9d0:      	add	r3, r5, #68
   1c9d4:      	add	r1, pc, lr
   1c9d8:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x10318
   1c9dc:      	strheq	r5, [r0], -r12
   1c9e0:      	andeq	r3, r0, r12, asr #23
   1c9e4:      	andeq	r5, r0, r8, ror #23
   1c9e8:      	muleq	r0, r4, r10
   1c9ec:      	andeq	r5, r0, r12, ror #23
   1c9f0:      	andeq	r5, r0, r4, asr #23

0001c9f4 <wlxs_view_transform_to_global>:
   1c9f4:      	push	{r4, r5, r6, lr}
   1c9f8:      	subs	r6, r0, #0
   1c9fc:      	mov	r5, r1
   1ca00:      	mov	r4, r2
   1ca04:      	beq	0x1ca2c <wlxs_view_transform_to_global+0x38> @ imm = #0x20
   1ca08:      	cmp	r2, #0
   1ca0c:      	cmpne	r1, #0
   1ca10:      	beq	0x1ca50 <wlxs_view_transform_to_global+0x5c> @ imm = #0x38
   1ca14:      	bl	0x1c4f4 <wlxs_view_update_transform> @ imm = #-0x528
   1ca18:      	add	r0, r6, #96
   1ca1c:      	mov	r1, r5
   1ca20:      	mov	r2, r4
   1ca24:      	pop	{r4, r5, r6, lr}
   1ca28:      	b	0x1c080 <wlxs_surface_post_frame+0x6a8> @ imm = #-0x9b0
   1ca2c:      	ldr	r2, [pc, #0x40]         @ 0x1ca74 <wlxs_view_transform_to_global+0x80>
   1ca30:      	ldr	r6, [pc, #0x40]         @ 0x1ca78 <wlxs_view_transform_to_global+0x84>
   1ca34:      	ldr	r5, [pc, #0x40]         @ 0x1ca7c <wlxs_view_transform_to_global+0x88>
   1ca38:      	add	lr, pc, r2
   1ca3c:      	add	r0, pc, r6
   1ca40:      	mov	r2, #316
   1ca44:      	add	r3, lr, #100
   1ca48:      	add	r1, pc, r5
   1ca4c:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x1038c
   1ca50:      	ldr	r3, [pc, #0x28]         @ 0x1ca80 <wlxs_view_transform_to_global+0x8c>
   1ca54:      	movw	r2, #0x13d
   1ca58:      	ldr	r0, [pc, #0x24]         @ 0x1ca84 <wlxs_view_transform_to_global+0x90>
   1ca5c:      	ldr	r12, [pc, #0x24]        @ 0x1ca88 <wlxs_view_transform_to_global+0x94>
   1ca60:      	add	r1, pc, r3
   1ca64:      	add	r3, r1, #100
   1ca68:      	add	r0, pc, r0
   1ca6c:      	add	r1, pc, r12
   1ca70:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x103b0
   1ca74:      	andeq	r5, r0, r4, lsr #20
   1ca78:      	andeq	r3, r0, r12, lsr r11
   1ca7c:      	andeq	r5, r0, r0, asr r11
   1ca80:      	strdeq	r5, r6, [r0], -r12
   1ca84:      	andeq	r5, r0, r0, asr r11
   1ca88:      	andeq	r5, r0, r12, lsr #22

0001ca8c <wlxs_view_get_transformed_bounding_rect>:
   1ca8c:      	push	{r4, r5, r6, r7, lr}
   1ca90:      	mov	r5, r1
   1ca94:      	sub	sp, sp, #36
   1ca98:      	ldr	r12, [r1]
   1ca9c:      	ldr	r2, [r5, #0x8]
   1caa0:      	add	r4, sp, #4
   1caa4:      	ldr	r1, [r1, #0x4]
   1caa8:      	add	r7, sp, #36
   1caac:      	ldr	r3, [r5, #0xc]
   1cab0:      	mov	r6, r0
   1cab4:      	lsl	r0, r12, #8
   1cab8:      	lsl	r12, r2, #8
   1cabc:      	lsl	lr, r1, #8
   1cac0:      	str	r0, [sp]
   1cac4:      	lsl	r1, r3, #8
   1cac8:      	str	r0, [sp, #0x10]
   1cacc:      	str	lr, [sp, #0x4]
   1cad0:      	str	lr, [sp, #0xc]
   1cad4:      	str	r12, [sp, #0x8]
   1cad8:      	str	r12, [sp, #0x18]
   1cadc:      	str	r1, [sp, #0x14]
   1cae0:      	str	r1, [sp, #0x1c]
   1cae4:      	sub	r1, r4, #4
   1cae8:      	mov	r2, r4
   1caec:      	mov	r0, r6
   1caf0:      	add	r4, r4, #8
   1caf4:      	bl	0x1c9f4 <wlxs_view_transform_to_global> @ imm = #-0x108
   1caf8:      	cmp	r4, r7
   1cafc:      	bne	0x1cae4 <wlxs_view_get_transformed_bounding_rect+0x58> @ imm = #-0x20
   1cb00:      	mov	r0, r5
   1cb04:      	mov	r1, #4
   1cb08:      	mov	r2, sp
   1cb0c:      	bl	0x18590 <wlxs_bounding_rect> @ imm = #-0x4584
   1cb10:      	add	sp, sp, #36
   1cb14:      	pop	{r4, r5, r6, r7, pc}
   1cb18:      	push	{r4, r5, r6, r7, r8, r9, r10, lr}
   1cb1c:      	sub	sp, sp, #40
   1cb20:      	mov	r9, r0
   1cb24:      	add	r0, r0, #12
   1cb28:      	mov	r4, r1
   1cb2c:      	mov	r5, r2
   1cb30:      	mov	r7, r3
   1cb34:      	ldrb	r6, [sp, #0x4c]
   1cb38:      	bl	0xc92c <wl_list_empty@plt> @ imm = #-0x10214
   1cb3c:      	cmp	r0, #0
   1cb40:      	bne	0x1cc40 <wlxs_view_get_transformed_bounding_rect+0x1b4> @ imm = #0xf8
   1cb44:      	cmp	r6, #0
   1cb48:      	ldr	r2, [sp, #0x48]
   1cb4c:      	add	r0, r4, r7
   1cb50:      	str	r4, [sp, #0x8]
   1cb54:      	add	r3, r5, r2
   1cb58:      	str	r0, [sp, #0x10]
   1cb5c:      	str	r5, [sp, #0xc]
   1cb60:      	add	r6, sp, #8
   1cb64:      	str	r3, [sp, #0x14]
   1cb68:      	beq	0x1cc2c <wlxs_view_get_transformed_bounding_rect+0x1a0> @ imm = #0xbc
   1cb6c:      	mov	r1, r6
   1cb70:      	mov	r0, r9
   1cb74:      	bl	0x1ca8c <wlxs_view_get_transformed_bounding_rect> @ imm = #-0xf0
   1cb78:      	ldr	r1, [r9]
   1cb7c:      	ldr	r2, [r1, #0x4]
   1cb80:      	ldr	r4, [r2, #0x14]
   1cb84:      	cmp	r4, #0
   1cb88:      	addne	r5, sp, #24
   1cb8c:      	bne	0x1cba8 <wlxs_view_get_transformed_bounding_rect+0x11c> @ imm = #0x14
   1cb90:      	b	0x1cc60 <wlxs_view_get_transformed_bounding_rect+0x1d4> @ imm = #0xc8
   1cb94:      	ldr	r4, [r4, #0x4]
   1cb98:      	cmp	r4, #0
   1cb9c:      	beq	0x1cc48 <wlxs_view_get_transformed_bounding_rect+0x1bc> @ imm = #0xa4
   1cba0:      	ldr	r0, [r9]
   1cba4:      	ldr	r2, [r0, #0x4]
   1cba8:      	add	r8, r2, #16
   1cbac:      	cmp	r4, r8
   1cbb0:      	beq	0x1cc40 <wlxs_view_get_transformed_bounding_rect+0x1b4> @ imm = #0x88
   1cbb4:      	ldm	r6, {r0, r1, r2, r3}
   1cbb8:      	ldr	r8, [r4, #0x1c]
   1cbbc:      	ldr	r7, [r4, #0x20]
   1cbc0:      	stm	r5, {r0, r1, r2, r3}
   1cbc4:      	mov	r0, r4
   1cbc8:      	bl	0x142d0 <wlxs_output_get_width> @ imm = #-0x8900
   1cbcc:      	mov	r10, r0
   1cbd0:      	mov	r0, r4
   1cbd4:      	bl	0x14354 <wlxs_output_get_height> @ imm = #-0x8888
   1cbd8:      	mov	r1, r8
   1cbdc:      	mov	r2, r7
   1cbe0:      	mov	r3, r10
   1cbe4:      	str	r0, [sp]
   1cbe8:      	mov	r0, r5
   1cbec:      	bl	0x1721c <wlxs_rect_intersect> @ imm = #-0x59d8
   1cbf0:      	cmp	r0, #0
   1cbf4:      	beq	0x1cb94 <wlxs_view_get_transformed_bounding_rect+0x108> @ imm = #-0x68
   1cbf8:      	ldr	r12, [sp, #0x1c]
   1cbfc:      	mov	r0, r4
   1cc00:      	ldr	r1, [sp, #0x18]
   1cc04:      	ldr	r3, [sp, #0x20]
   1cc08:      	ldr	lr, [sp, #0x24]
   1cc0c:      	mov	r2, r12
   1cc10:      	rsb	r3, r1, r3
   1cc14:      	rsb	r8, r12, lr
   1cc18:      	str	r8, [sp]
   1cc1c:      	bl	0x14548 <wlxs_output_init+0x170> @ imm = #-0x86dc
   1cc20:      	mov	r0, r4
   1cc24:      	bl	0x145dc <wlxs_output_trigger_update> @ imm = #-0x8650
   1cc28:      	b	0x1cb94 <wlxs_view_get_transformed_bounding_rect+0x108> @ imm = #-0x9c
   1cc2c:      	mov	r0, r9
   1cc30:      	mov	r1, r6
   1cc34:      	bl	0x1c1f0 <wlxs_surface_add_view+0xb0> @ imm = #-0xa4c
   1cc38:      	cmp	r0, #0
   1cc3c:      	bne	0x1cb6c <wlxs_view_get_transformed_bounding_rect+0xe0> @ imm = #-0xd8
   1cc40:      	add	sp, sp, #40
   1cc44:      	pop	{r4, r5, r6, r7, r8, r9, r10, pc}
   1cc48:      	ldr	r1, [pc, #0x28]         @ 0x1cc78 <wlxs_view_get_transformed_bounding_rect+0x1ec>
   1cc4c:      	mov	r2, #208
   1cc50:      	ldr	r5, [pc, #0x24]         @ 0x1cc7c <wlxs_view_get_transformed_bounding_rect+0x1f0>
   1cc54:      	add	r0, pc, r1
   1cc58:      	add	r1, pc, r5
   1cc5c:      	bl	0x1ea54 <npe_abort>     @ imm = #0x1df0
   1cc60:      	ldr	r6, [pc, #0x18]         @ 0x1cc80 <wlxs_view_get_transformed_bounding_rect+0x1f4>
   1cc64:      	mov	r2, #208
   1cc68:      	ldr	r9, [pc, #0x14]         @ 0x1cc84 <wlxs_view_get_transformed_bounding_rect+0x1f8>
   1cc6c:      	add	r0, pc, r6
   1cc70:      	add	r1, pc, r9
   1cc74:      	bl	0x1ea54 <npe_abort>     @ imm = #0x1dd8
   1cc78:      	andeq	r3, r0, r8, lsl lr
   1cc7c:      	andeq	r5, r0, r0, asr #18
   1cc80:      	andeq	r5, r0, r4, ror r9
   1cc84:      	andeq	r5, r0, r8, lsr #18
   1cc88:      	push	{r4, r5, r6, r7, r8, r9, r10, lr}
   1cc8c:      	mov	r10, r1
   1cc90:      	ldr	r1, [r1, #0x8]
   1cc94:      	sub	sp, sp, #8
   1cc98:      	mov	r6, r3
   1cc9c:      	mov	r5, r0
   1cca0:      	lsrs	r3, r1, #2
   1cca4:      	mov	r7, r2
   1cca8:      	ldrb	r9, [sp, #0x28]
   1ccac:      	beq	0x1ccfc <wlxs_view_get_transformed_bounding_rect+0x270> @ imm = #0x48
   1ccb0:      	mov	r2, #0
   1ccb4:      	mov	r8, #1
   1ccb8:      	mov	r4, r2
   1ccbc:      	ldr	r3, [r10, #0x10]
   1ccc0:      	mov	r0, r5
   1ccc4:      	ldr	r12, [r3, r2, lsl #2]
   1ccc8:      	cmp	r12, #0
   1cccc:      	beq	0x1ccec <wlxs_view_get_transformed_bounding_rect+0x260> @ imm = #0x18
   1ccd0:      	ldm	r12, {r2, r3}
   1ccd4:      	ldr	r1, [r12, #0xc]
   1ccd8:      	add	r2, r7, r2
   1ccdc:      	add	r3, r6, r3
   1cce0:      	str	r8, [sp]
   1cce4:      	bl	0x1cc88 <wlxs_view_get_transformed_bounding_rect+0x1fc> @ imm = #-0x64
   1cce8:      	ldr	r1, [r10, #0x8]
   1ccec:      	add	r4, r4, #1
   1ccf0:      	cmp	r4, r1, lsr #2
   1ccf4:      	mov	r2, r4
   1ccf8:      	blo	0x1ccbc <wlxs_view_get_transformed_bounding_rect+0x230> @ imm = #-0x44
   1ccfc:      	ldr	lr, [r10, #0x24]
   1cd00:      	mov	r0, r5
   1cd04:      	ldr	r3, [r10, #0x20]
   1cd08:      	mov	r1, r7
   1cd0c:      	str	r9, [sp, #0x4]
   1cd10:      	mov	r2, r6
   1cd14:      	str	lr, [sp]
   1cd18:      	bl	0x1cb18 <wlxs_view_get_transformed_bounding_rect+0x8c> @ imm = #-0x208
   1cd1c:      	add	sp, sp, #8
   1cd20:      	pop	{r4, r5, r6, r7, r8, r9, r10, pc}

0001cd24 <wlxs_view_damage>:
   1cd24:      	ldr	r1, [r0]
   1cd28:      	str	lr, [sp, #-0x4]!
   1cd2c:      	cmp	r1, #0
   1cd30:      	sub	sp, sp, #12
   1cd34:      	beq	0x1cd50 <wlxs_view_damage+0x2c> @ imm = #0x14
   1cd38:      	mov	r3, #0
   1cd3c:      	str	r3, [sp]
   1cd40:      	mov	r2, r3
   1cd44:      	bl	0x1cc88 <wlxs_view_get_transformed_bounding_rect+0x1fc> @ imm = #-0xc4
   1cd48:      	add	sp, sp, #12
   1cd4c:      	ldr	pc, [sp], #4
   1cd50:      	ldr	r3, [pc, #0x1c]         @ 0x1cd74 <wlxs_view_damage+0x50>
   1cd54:      	mov	r2, #241
   1cd58:      	ldr	r0, [pc, #0x18]         @ 0x1cd78 <wlxs_view_damage+0x54>
   1cd5c:      	ldr	r12, [pc, #0x18]        @ 0x1cd7c <wlxs_view_damage+0x58>
   1cd60:      	add	r1, pc, r3
   1cd64:      	add	r3, r1, #132
   1cd68:      	add	r0, pc, r0
   1cd6c:      	add	r1, pc, r12
   1cd70:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x106b0
   1cd74:      	strdeq	r5, r6, [r0], -r12
   1cd78:      	andeq	r4, r0, r4, asr r2
   1cd7c:      	andeq	r5, r0, r12, lsr #16

0001cd80 <wlxs_view_dirty_transform>:
   1cd80:      	push	{r4, lr}
   1cd84:      	subs	r4, r0, #0
   1cd88:      	beq	0x1ce28 <wlxs_view_dirty_transform+0xa8> @ imm = #0x98
   1cd8c:      	ldr	r3, [r4]
   1cd90:      	cmp	r3, #0
   1cd94:      	beq	0x1ce04 <wlxs_view_dirty_transform+0x84> @ imm = #0x68
   1cd98:      	ldr	r1, [r3, #0x4]
   1cd9c:      	cmp	r1, #0
   1cda0:      	beq	0x1cde0 <wlxs_view_dirty_transform+0x60> @ imm = #0x38
   1cda4:      	ldr	r2, [r4, #0x58]
   1cda8:      	tst	r2, #1
   1cdac:      	bne	0x1cdbc <wlxs_view_dirty_transform+0x3c> @ imm = #0x8
   1cdb0:      	bl	0x1cd24 <wlxs_view_damage> @ imm = #-0x94
   1cdb4:      	ldr	r0, [r4]
   1cdb8:      	ldr	r1, [r0, #0x4]
   1cdbc:      	mov	r0, r1
   1cdc0:      	bl	0x10c34 <wlxs_compositor_trigger_update> @ imm = #-0xc194
   1cdc4:      	ldr	r12, [r4]
   1cdc8:      	ldr	r3, [r4, #0x58]
   1cdcc:      	mov	r2, #1
   1cdd0:      	orr	r0, r3, #3
   1cdd4:      	str	r0, [r4, #0x58]
   1cdd8:      	strb	r2, [r12, #0xec]
   1cddc:      	pop	{r4, pc}
   1cde0:      	ldr	r4, [pc, #0x64]         @ 0x1ce4c <wlxs_view_dirty_transform+0xcc>
   1cde4:      	mov	r2, #251
   1cde8:      	ldr	r1, [pc, #0x60]         @ 0x1ce50 <wlxs_view_dirty_transform+0xd0>
   1cdec:      	ldr	r12, [pc, #0x60]        @ 0x1ce54 <wlxs_view_dirty_transform+0xd4>
   1cdf0:      	add	lr, pc, r4
   1cdf4:      	add	r0, pc, r1
   1cdf8:      	add	r3, lr, #152
   1cdfc:      	add	r1, pc, r12
   1ce00:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x10740
   1ce04:      	ldr	r3, [pc, #0x4c]         @ 0x1ce58 <wlxs_view_dirty_transform+0xd8>
   1ce08:      	mov	r2, #250
   1ce0c:      	ldr	r0, [pc, #0x48]         @ 0x1ce5c <wlxs_view_dirty_transform+0xdc>
   1ce10:      	ldr	lr, [pc, #0x48]         @ 0x1ce60 <wlxs_view_dirty_transform+0xe0>
   1ce14:      	add	r4, pc, r3
   1ce18:      	add	r0, pc, r0
   1ce1c:      	add	r3, r4, #152
   1ce20:      	add	r1, pc, lr
   1ce24:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x10764
   1ce28:      	ldr	r2, [pc, #0x34]         @ 0x1ce64 <wlxs_view_dirty_transform+0xe4>
   1ce2c:      	ldr	r12, [pc, #0x34]        @ 0x1ce68 <wlxs_view_dirty_transform+0xe8>
   1ce30:      	ldr	r4, [pc, #0x34]         @ 0x1ce6c <wlxs_view_dirty_transform+0xec>
   1ce34:      	add	r1, pc, r2
   1ce38:      	add	r3, r1, #152
   1ce3c:      	mov	r2, #249
   1ce40:      	add	r0, pc, r12
   1ce44:      	add	r1, pc, r4
   1ce48:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x10788
   1ce4c:      	andeq	r5, r0, r12, ror #12
   1ce50:      	andeq	r5, r0, r8, lsl r8
   1ce54:      	muleq	r0, r12, r7
   1ce58:      	andeq	r5, r0, r8, asr #12
   1ce5c:      	andeq	r3, r0, r4, ror #24
   1ce60:      	andeq	r5, r0, r8, ror r7
   1ce64:      	andeq	r5, r0, r8, lsr #12
   1ce68:      	andeq	r3, r0, r8, lsr r7
   1ce6c:      	andeq	r5, r0, r4, asr r7

0001ce70 <wlxs_view_disable_transform>:
   1ce70:      	push	{r3, lr}
   1ce74:      	subs	r3, r0, #0
   1ce78:      	beq	0x1ce8c <wlxs_view_disable_transform+0x1c> @ imm = #0xc
   1ce7c:      	mov	r2, #0
   1ce80:      	str	r2, [r3, #0x34]
   1ce84:      	pop	{r3, lr}
   1ce88:      	b	0x1cd80 <wlxs_view_dirty_transform> @ imm = #-0x110
   1ce8c:      	ldr	r0, [pc, #0x1c]         @ 0x1ceb0 <wlxs_view_disable_transform+0x40>
   1ce90:      	mov	r2, #392
   1ce94:      	ldr	r12, [pc, #0x18]        @ 0x1ceb4 <wlxs_view_disable_transform+0x44>
   1ce98:      	ldr	lr, [pc, #0x18]         @ 0x1ceb8 <wlxs_view_disable_transform+0x48>
   1ce9c:      	add	r1, pc, r0
   1cea0:      	add	r3, r1, #180
   1cea4:      	add	r0, pc, r12
   1cea8:      	add	r1, pc, lr
   1ceac:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x107ec
   1ceb0:      	andeq	r5, r0, r0, asr #11
   1ceb4:      	ldrdeq	r3, r4, [r0], -r4
   1ceb8:      	strdeq	r5, r6, [r0], -r0

0001cebc <wlxs_view_move>:
   1cebc:      	push	{r4, r5, r6, lr}
   1cec0:      	subs	r6, r0, #0
   1cec4:      	beq	0x1cf14 <wlxs_view_move+0x58> @ imm = #0x48
   1cec8:      	ldr	r3, [r6, #0x3c]
   1cecc:      	ldr	r4, [r6, #0x38]
   1ced0:      	rsb	r5, r3, r2
   1ced4:      	rsb	r4, r4, r1
   1ced8:      	orrs	r3, r4, r5
   1cedc:      	popeq	{r4, r5, r6, pc}
   1cee0:      	bl	0x1cd80 <wlxs_view_dirty_transform> @ imm = #-0x168
   1cee4:      	mov	r3, r6
   1cee8:      	mov	r0, #4
   1ceec:      	ldr	r1, [r3, #0x38]
   1cef0:      	subs	r0, r0, #1
   1cef4:      	ldr	r2, [r3, #0x3c]
   1cef8:      	add	r3, r3, #8
   1cefc:      	add	r12, r1, r4
   1cf00:      	str	r12, [r3, #0x30]
   1cf04:      	add	lr, r2, r5
   1cf08:      	str	lr, [r3, #0x34]
   1cf0c:      	bne	0x1ceec <wlxs_view_move+0x30> @ imm = #-0x28
   1cf10:      	pop	{r4, r5, r6, pc}
   1cf14:      	ldr	r5, [pc, #0x1c]         @ 0x1cf38 <wlxs_view_move+0x7c>
   1cf18:      	movw	r2, #0x191
   1cf1c:      	ldr	r4, [pc, #0x18]         @ 0x1cf3c <wlxs_view_move+0x80>
   1cf20:      	ldr	r1, [pc, #0x18]         @ 0x1cf40 <wlxs_view_move+0x84>
   1cf24:      	add	r6, pc, r5
   1cf28:      	add	r0, pc, r4
   1cf2c:      	add	r3, r6, #208
   1cf30:      	add	r1, pc, r1
   1cf34:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x10874
   1cf38:      	andeq	r5, r0, r8, lsr r5
   1cf3c:      	andeq	r3, r0, r0, asr r6
   1cf40:      	andeq	r5, r0, r8, ror #12

0001cf44 <wlxs_view_set_vertex>:
   1cf44:      	cmp	r0, #0
   1cf48:      	push	{r4, r5, r6, lr}
   1cf4c:      	mov	r5, r2
   1cf50:      	mov	r6, r3
   1cf54:      	beq	0x1cfa0 <wlxs_view_set_vertex+0x5c> @ imm = #0x44
   1cf58:      	add	r4, r0, r1, lsl #3
   1cf5c:      	ldr	r3, [r4, #0x38]
   1cf60:      	cmp	r3, r2
   1cf64:      	beq	0x1cf80 <wlxs_view_set_vertex+0x3c> @ imm = #0x14
   1cf68:      	ldr	r2, [r0, #0x58]
   1cf6c:      	tst	r2, #1
   1cf70:      	beq	0x1cf98 <wlxs_view_set_vertex+0x54> @ imm = #0x20
   1cf74:      	str	r5, [r4, #0x38]
   1cf78:      	str	r6, [r4, #0x3c]
   1cf7c:      	pop	{r4, r5, r6, pc}
   1cf80:      	ldr	r1, [r4, #0x3c]
   1cf84:      	cmp	r1, r6
   1cf88:      	popeq	{r4, r5, r6, pc}
   1cf8c:      	ldr	r2, [r0, #0x58]
   1cf90:      	tst	r2, #1
   1cf94:      	bne	0x1cf74 <wlxs_view_set_vertex+0x30> @ imm = #-0x28
   1cf98:      	bl	0x1cd80 <wlxs_view_dirty_transform> @ imm = #-0x220
   1cf9c:      	b	0x1cf74 <wlxs_view_set_vertex+0x30> @ imm = #-0x30
   1cfa0:      	ldr	r0, [pc, #0x1c]         @ 0x1cfc4 <wlxs_view_set_vertex+0x80>
   1cfa4:      	movw	r2, #0x1a7
   1cfa8:      	ldr	r5, [pc, #0x18]         @ 0x1cfc8 <wlxs_view_set_vertex+0x84>
   1cfac:      	ldr	r6, [pc, #0x18]         @ 0x1cfcc <wlxs_view_set_vertex+0x88>
   1cfb0:      	add	r4, pc, r0
   1cfb4:      	add	r3, r4, #224
   1cfb8:      	add	r0, pc, r5
   1cfbc:      	add	r1, pc, r6
   1cfc0:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x10900
   1cfc4:      	andeq	r5, r0, r12, lsr #9
   1cfc8:      	andeq	r3, r0, r0, asr #11
   1cfcc:      	ldrdeq	r5, r6, [r0], -r12

0001cfd0 <wlxs_view_set_alpha>:
   1cfd0:      	cmp	r0, #0
   1cfd4:      	push	{r3, lr}
   1cfd8:      	beq	0x1d018 <wlxs_view_set_alpha+0x48> @ imm = #0x38
   1cfdc:      	ldr	r3, [r0, #0xf0]
   1cfe0:      	cmp	r3, r1
   1cfe4:      	popeq	{r3, pc}
   1cfe8:      	cmp	r3, #254
   1cfec:      	str	r1, [r0, #0xf0]
   1cff0:      	movhi	r3, #0
   1cff4:      	movls	r3, #1
   1cff8:      	cmp	r1, #254
   1cffc:      	eorls	r3, r3, #1
   1d000:      	cmp	r3, #0
   1d004:      	ldrne	r3, [r0, #0x58]
   1d008:      	orrne	r3, r3, #2
   1d00c:      	strne	r3, [r0, #0x58]
   1d010:      	pop	{r3, lr}
   1d014:      	b	0x1cd24 <wlxs_view_damage> @ imm = #-0x2f8
   1d018:      	ldr	r0, [pc, #0x1c]         @ 0x1d03c <wlxs_view_set_alpha+0x6c>
   1d01c:      	movw	r2, #0x1b9
   1d020:      	ldr	r12, [pc, #0x18]        @ 0x1d040 <wlxs_view_set_alpha+0x70>
   1d024:      	ldr	lr, [pc, #0x18]         @ 0x1d044 <wlxs_view_set_alpha+0x74>
   1d028:      	add	r1, pc, r0
   1d02c:      	add	r3, r1, #248
   1d030:      	add	r0, pc, r12
   1d034:      	add	r1, pc, lr
   1d038:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x10978
   1d03c:      	andeq	r5, r0, r4, lsr r4
   1d040:      	andeq	r3, r0, r8, asr #10
   1d044:      	andeq	r5, r0, r4, ror #10

0001d048 <wlxs_view_set_order>:
   1d048:      	push	{r3, r4, r5, lr}
   1d04c:      	subs	r4, r0, #0
   1d050:      	beq	0x1d0ac <wlxs_view_set_order+0x64> @ imm = #0x54
   1d054:      	ldr	r5, [r4]
   1d058:      	cmp	r5, #0
   1d05c:      	beq	0x1d0d0 <wlxs_view_set_order+0x88> @ imm = #0x6c
   1d060:      	ldr	r3, [r4, #0x1c]
   1d064:      	cmp	r3, r1
   1d068:      	popeq	{r3, r4, r5, pc}
   1d06c:      	str	r1, [r4, #0x1c]
   1d070:      	add	r0, r4, #12
   1d074:      	bl	0xc92c <wl_list_empty@plt> @ imm = #-0x10750
   1d078:      	cmp	r0, #0
   1d07c:      	beq	0x1d08c <wlxs_view_set_order+0x44> @ imm = #0x8
   1d080:      	mov	r0, r4
   1d084:      	pop	{r3, r4, r5, lr}
   1d088:      	b	0x1cd24 <wlxs_view_damage> @ imm = #-0x36c
   1d08c:      	mov	r0, r4
   1d090:      	bl	0x1c3f8 <wlxs_view_unmap> @ imm = #-0xca0
   1d094:      	ldr	r0, [r5, #0x4]
   1d098:      	mov	r1, r4
   1d09c:      	bl	0x10ce4 <wlxs_compositor_add_view> @ imm = #-0xc3c0
   1d0a0:      	mov	r0, r4
   1d0a4:      	pop	{r3, r4, r5, lr}
   1d0a8:      	b	0x1cd24 <wlxs_view_damage> @ imm = #-0x38c
   1d0ac:      	ldr	r2, [pc, #0x40]         @ 0x1d0f4 <wlxs_view_set_order+0xac>
   1d0b0:      	ldr	lr, [pc, #0x40]         @ 0x1d0f8 <wlxs_view_set_order+0xb0>
   1d0b4:      	ldr	r1, [pc, #0x40]         @ 0x1d0fc <wlxs_view_set_order+0xb4>
   1d0b8:      	add	r12, pc, r2
   1d0bc:      	add	r0, pc, lr
   1d0c0:      	mov	r2, #456
   1d0c4:      	add	r3, r12, #268
   1d0c8:      	add	r1, pc, r1
   1d0cc:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x10a0c
   1d0d0:      	ldr	r0, [pc, #0x28]         @ 0x1d100 <wlxs_view_set_order+0xb8>
   1d0d4:      	movw	r2, #0x1ca
   1d0d8:      	ldr	r4, [pc, #0x24]         @ 0x1d104 <wlxs_view_set_order+0xbc>
   1d0dc:      	ldr	r5, [pc, #0x24]         @ 0x1d108 <wlxs_view_set_order+0xc0>
   1d0e0:      	add	r1, pc, r0
   1d0e4:      	add	r3, r1, #268
   1d0e8:      	add	r0, pc, r4
   1d0ec:      	add	r1, pc, r5
   1d0f0:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x10a30
   1d0f4:      	andeq	r5, r0, r4, lsr #7
   1d0f8:      	strheq	r3, [r0], -r12
   1d0fc:      	ldrdeq	r5, r6, [r0], -r0
   1d100:      	andeq	r5, r0, r12, ror r3
   1d104:      	ldrdeq	r3, r4, [r0], -r4
   1d108:      	andeq	r5, r0, r12, lsr #9
   1d10c:      	push	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
   1d110:      	mov	r6, r0
   1d114:      	ldr	r11, [r3]
   1d118:      	sub	sp, sp, #44
   1d11c:      	lsrs	r0, r11, #2
   1d120:      	str	r3, [sp, #0xc]
   1d124:      	str	r1, [sp, #0x10]
   1d128:      	str	r2, [sp, #0x14]
   1d12c:      	ldr	r10, [sp, #0x50]
   1d130:      	ldr	r8, [sp, #0x54]
   1d134:      	beq	0x1d1e4 <wlxs_view_set_order+0x19c> @ imm = #0xa8
   1d138:      	mov	r2, #0
   1d13c:      	add	r7, sp, #24
   1d140:      	mov	r4, r2
   1d144:      	mov	r9, r10
   1d148:      	ldr	r5, [r9]
   1d14c:      	mov	r0, r6
   1d150:      	mov	r1, r7
   1d154:      	ldr	r2, [r5, r2, lsl #2]
   1d158:      	cmp	r2, #0
   1d15c:      	beq	0x1d1d4 <wlxs_view_set_order+0x18c> @ imm = #0x70
   1d160:      	ldr	r3, [r2]
   1d164:      	ldr	r5, [r2, #0xc]
   1d168:      	ldr	r12, [sp, #0x10]
   1d16c:      	ldr	r10, [r2, #0x4]
   1d170:      	add	r11, r12, r3
   1d174:      	ldr	r3, [sp, #0x14]
   1d178:      	ldr	r2, [r5, #0x24]
   1d17c:      	ldr	lr, [r5, #0x20]
   1d180:      	add	r10, r3, r10
   1d184:      	add	r12, r10, r2
   1d188:      	str	r11, [sp, #0x18]
   1d18c:      	add	lr, r11, lr
   1d190:      	str	r12, [sp, #0x24]
   1d194:      	str	lr, [sp, #0x20]
   1d198:      	str	r10, [sp, #0x1c]
   1d19c:      	bl	0x1ca8c <wlxs_view_get_transformed_bounding_rect> @ imm = #-0x718
   1d1a0:      	mov	r0, r8
   1d1a4:      	mov	r1, r7
   1d1a8:      	bl	0x172c4 <wlxs_rects_bounding> @ imm = #-0x5eec
   1d1ac:      	mov	r1, r11
   1d1b0:      	add	r0, r5, #16
   1d1b4:      	mov	r2, r10
   1d1b8:      	str	r0, [sp]
   1d1bc:      	add	r3, r5, #8
   1d1c0:      	str	r8, [sp, #0x4]
   1d1c4:      	mov	r0, r6
   1d1c8:      	bl	0x1d10c <wlxs_view_set_order+0xc4> @ imm = #-0xc4
   1d1cc:      	ldr	r1, [sp, #0xc]
   1d1d0:      	ldr	r11, [r1]
   1d1d4:      	add	r4, r4, #1
   1d1d8:      	cmp	r4, r11, lsr #2
   1d1dc:      	mov	r2, r4
   1d1e0:      	blo	0x1d148 <wlxs_view_set_order+0x100> @ imm = #-0xa0
   1d1e4:      	add	sp, sp, #44
   1d1e8:      	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}

0001d1ec <wlxs_view_setup_transform>:
   1d1ec:      	push	{r3, r4, r5, lr}
   1d1f0:      	subs	r4, r0, #0
   1d1f4:      	beq	0x1d248 <wlxs_view_setup_transform+0x5c> @ imm = #0x4c
   1d1f8:      	ldr	r3, [r4, #0x34]
   1d1fc:      	cmp	r3, #0
   1d200:      	popne	{r3, r4, r5, pc}
   1d204:      	bl	0x1c4b4 <wlxs_view_get_src_width> @ imm = #-0xd58
   1d208:      	mov	r5, r0
   1d20c:      	mov	r0, r4
   1d210:      	bl	0x1c4d4 <wlxs_view_get_src_height> @ imm = #-0xd44
   1d214:      	ldr	r12, [r4, #0x3c]
   1d218:      	ldr	r1, [r4, #0x38]
   1d21c:      	mov	r2, #1
   1d220:      	str	r2, [r4, #0x34]
   1d224:      	add	r3, r1, r5
   1d228:      	str	r12, [r4, #0x44]
   1d22c:      	str	r1, [r4, #0x48]
   1d230:      	str	r3, [r4, #0x40]
   1d234:      	str	r3, [r4, #0x50]
   1d238:      	add	r0, r12, r0
   1d23c:      	str	r0, [r4, #0x4c]
   1d240:      	str	r0, [r4, #0x54]
   1d244:      	pop	{r3, r4, r5, pc}
   1d248:      	ldr	r4, [pc, #0x1c]         @ 0x1d26c <wlxs_view_setup_transform+0x80>
   1d24c:      	movw	r2, #0x16e
   1d250:      	ldr	lr, [pc, #0x18]         @ 0x1d270 <wlxs_view_setup_transform+0x84>
   1d254:      	ldr	r12, [pc, #0x18]        @ 0x1d274 <wlxs_view_setup_transform+0x88>
   1d258:      	add	r5, pc, r4
   1d25c:      	add	r0, pc, lr
   1d260:      	add	r3, r5, #288
   1d264:      	add	r1, pc, r12
   1d268:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x10ba8
   1d26c:      	andeq	r5, r0, r4, lsl #4
   1d270:      	andeq	r3, r0, r12, lsl r3
   1d274:      	andeq	r5, r0, r4, lsr r3
   1d278:      	ldr	r3, [r0, #0x58]
   1d27c:      	tst	r1, r3
   1d280:      	moveq	r0, #0
   1d284:      	movne	r0, #1
   1d288:      	bx	lr
   1d28c:      	ldr	r3, [r0]
   1d290:      	push	{r4, r5, r6, r7, lr}
   1d294:      	sub	sp, sp, #28
   1d298:      	ldr	r12, [r3, #0x24]
   1d29c:      	add	r5, sp, #8
   1d2a0:      	ldr	r2, [r3, #0x20]
   1d2a4:      	mov	r4, r0
   1d2a8:      	mov	r7, r1
   1d2ac:      	mov	r1, r5
   1d2b0:      	mov	r6, #0
   1d2b4:      	str	r12, [sp, #0x14]
   1d2b8:      	str	r2, [sp, #0x10]
   1d2bc:      	str	r6, [sp, #0x8]
   1d2c0:      	str	r6, [sp, #0xc]
   1d2c4:      	bl	0x1ca8c <wlxs_view_get_transformed_bounding_rect> @ imm = #-0x840
   1d2c8:      	ldr	r3, [r4]
   1d2cc:      	mov	r1, r6
   1d2d0:      	mov	r2, r6
   1d2d4:      	str	r5, [sp, #0x4]
   1d2d8:      	add	r0, r3, #16
   1d2dc:      	add	r3, r3, #8
   1d2e0:      	str	r0, [sp]
   1d2e4:      	mov	r0, r4
   1d2e8:      	bl	0x1d10c <wlxs_view_set_order+0xc4> @ imm = #-0x1e4
   1d2ec:      	add	r0, r4, #260
   1d2f0:      	mov	r1, r5
   1d2f4:      	mov	r2, r7
   1d2f8:      	bl	0x18298 <wlxs_region_copy_inversion> @ imm = #-0x5068
   1d2fc:      	add	sp, sp, #28
   1d300:      	pop	{r4, r5, r6, r7, pc}
   1d304:      	push	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
   1d308:      	add	r9, r0, #248
   1d30c:      	mov	r6, r0
   1d310:      	sub	sp, sp, #52
   1d314:      	mov	r0, r9
   1d318:      	bl	0x174d8 <wlxs_region_clear> @ imm = #-0x5e48
   1d31c:      	ldr	r2, [r6, #0xf0]
   1d320:      	ldr	r3, [r6, #0x58]
   1d324:      	cmp	r2, #254
   1d328:      	bic	r0, r3, #2
   1d32c:      	str	r0, [r6, #0x58]
   1d330:      	bhi	0x1d33c <wlxs_view_setup_transform+0x150> @ imm = #0x4
   1d334:      	add	sp, sp, #52
   1d338:      	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}
   1d33c:      	mov	r1, r9
   1d340:      	ldr	r0, [r6]
   1d344:      	ldrb	r2, [r6, #0x110]
   1d348:      	bl	0x1b6e0 <wlxs_surface_frame+0x104> @ imm = #-0x1c70
   1d34c:      	ldr	r1, [r6, #0x20]
   1d350:      	cmp	r1, #0
   1d354:      	bne	0x1d4d8 <wlxs_view_setup_transform+0x2ec> @ imm = #0x17c
   1d358:      	ldr	r3, [r6, #0x34]
   1d35c:      	cmp	r3, #0
   1d360:      	bne	0x1d3fc <wlxs_view_setup_transform+0x210> @ imm = #0x94
   1d364:      	ldr	r7, [r6, #0x38]
   1d368:      	tst	r7, #255
   1d36c:      	bne	0x1d3fc <wlxs_view_setup_transform+0x210> @ imm = #0x88
   1d370:      	ldr	lr, [r6, #0x3c]
   1d374:      	tst	lr, #255
   1d378:      	bne	0x1d3fc <wlxs_view_setup_transform+0x210> @ imm = #0x7c
   1d37c:      	cmp	r7, #0
   1d380:      	add	r6, r7, #255
   1d384:      	add	r1, lr, #255
   1d388:      	mov	r0, r9
   1d38c:      	movlt	r7, r6
   1d390:      	cmp	lr, #0
   1d394:      	asr	r9, r7, #8
   1d398:      	movlt	lr, r1
   1d39c:      	add	r1, sp, #16
   1d3a0:      	asr	r8, lr, #8
   1d3a4:      	bl	0x184bc <wlxs_region_rectangles> @ imm = #-0x4ef0
   1d3a8:      	ldr	r12, [sp, #0x10]
   1d3ac:      	cmp	r12, #0
   1d3b0:      	ble	0x1d334 <wlxs_view_setup_transform+0x148> @ imm = #-0x84
   1d3b4:      	add	r10, r0, r12, lsl #4
   1d3b8:      	add	r5, r0, #8
   1d3bc:      	ldmdb	r5, {r1, r2}
   1d3c0:      	add	r0, r0, #16
   1d3c4:      	add	r5, r5, #16
   1d3c8:      	add	r11, r1, r9
   1d3cc:      	add	r2, r2, r8
   1d3d0:      	str	r11, [r5, #-0x18]
   1d3d4:      	str	r2, [r5, #-0x14]
   1d3d8:      	ldr	r4, [r0, #-0x8]
   1d3dc:      	ldr	r3, [r0, #-0x4]
   1d3e0:      	add	r7, r4, r9
   1d3e4:      	str	r7, [r0, #-0x8]
   1d3e8:      	add	lr, r3, r8
   1d3ec:      	str	lr, [r0, #-0x4]
   1d3f0:      	cmp	r0, r10
   1d3f4:      	bne	0x1d3bc <wlxs_view_setup_transform+0x1d0> @ imm = #-0x40
   1d3f8:      	b	0x1d334 <wlxs_view_setup_transform+0x148> @ imm = #-0xcc
   1d3fc:      	mov	r0, r6
   1d400:      	bl	0x1c4f4 <wlxs_view_update_transform> @ imm = #-0xf14
   1d404:      	add	r1, sp, #12
   1d408:      	mov	r0, r9
   1d40c:      	bl	0x184bc <wlxs_region_rectangles> @ imm = #-0x4f58
   1d410:      	ldr	r1, [sp, #0xc]
   1d414:      	subs	r8, r1, #1
   1d418:      	bmi	0x1d334 <wlxs_view_setup_transform+0x148> @ imm = #-0xec
   1d41c:      	add	r6, r6, #96
   1d420:      	add	r1, r0, r1, lsl #4
   1d424:      	add	r11, sp, #20
   1d428:      	add	r5, sp, #52
   1d42c:      	add	r10, sp, #16
   1d430:      	ldmdb	r1, {r2, r3}
   1d434:      	mov	r4, r11
   1d438:      	ldr	r12, [r1, #-0xc]
   1d43c:      	sub	r7, r1, #16
   1d440:      	ldr	lr, [r1, #-0x10]
   1d444:      	lsl	r3, r3, #8
   1d448:      	lsl	r2, r2, #8
   1d44c:      	str	r3, [sp, #0x24]
   1d450:      	lsl	r0, r12, #8
   1d454:      	str	r2, [sp, #0x18]
   1d458:      	lsl	r1, lr, #8
   1d45c:      	str	r0, [sp, #0x14]
   1d460:      	str	r1, [sp, #0x10]
   1d464:      	str	r0, [sp, #0x1c]
   1d468:      	str	r1, [sp, #0x20]
   1d46c:      	str	r2, [sp, #0x28]
   1d470:      	str	r3, [sp, #0x2c]
   1d474:      	sub	r1, r4, #4
   1d478:      	mov	r2, r4
   1d47c:      	mov	r0, r6
   1d480:      	add	r4, r4, #8
   1d484:      	bl	0x1c080 <wlxs_surface_post_frame+0x6a8> @ imm = #-0x140c
   1d488:      	cmp	r4, r5
   1d48c:      	bne	0x1d474 <wlxs_view_setup_transform+0x288> @ imm = #-0x20
   1d490:      	mov	r0, r7
   1d494:      	mov	r1, #4
   1d498:      	mov	r2, r10
   1d49c:      	bl	0x1870c <wlxs_inner_rect> @ imm = #-0x4d98
   1d4a0:      	mov	r0, r7
   1d4a4:      	bl	0x171ec <wlxs_rect_is_empty> @ imm = #-0x62c0
   1d4a8:      	cmp	r0, #0
   1d4ac:      	bne	0x1d4c8 <wlxs_view_setup_transform+0x2dc> @ imm = #0x14
   1d4b0:      	sub	r8, r8, #1
   1d4b4:      	mov	r1, r7
   1d4b8:      	cmn	r8, #1
   1d4bc:      	bne	0x1d430 <wlxs_view_setup_transform+0x244> @ imm = #-0x94
   1d4c0:      	add	sp, sp, #52
   1d4c4:      	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}
   1d4c8:      	mov	r0, r9
   1d4cc:      	mov	r1, r8
   1d4d0:      	bl	0x174fc <wlxs_region_reset+0x18> @ imm = #-0x5fdc
   1d4d4:      	b	0x1d4b0 <wlxs_view_setup_transform+0x2c4> @ imm = #-0x2c
   1d4d8:      	ldr	r4, [r6, #0x24]
   1d4dc:      	ldr	r5, [r6, #0x28]
   1d4e0:      	cmp	r4, #0
   1d4e4:      	ldr	lr, [r6, #0x2c]
   1d4e8:      	addgt	r1, r4, #255
   1d4ec:      	ldr	r11, [r6, #0x30]
   1d4f0:      	movle	r1, r4
   1d4f4:      	add	r7, r1, #255
   1d4f8:      	cmp	r1, #0
   1d4fc:      	add	r8, r4, lr
   1d500:      	add	r0, r5, r11
   1d504:      	movlt	r1, r7
   1d508:      	cmp	r5, #0
   1d50c:      	addgt	r7, r5, #255
   1d510:      	asr	r1, r1, #8
   1d514:      	movle	r7, r5
   1d518:      	cmp	r7, #0
   1d51c:      	add	r12, r7, #255
   1d520:      	movge	r12, r7
   1d524:      	cmp	r8, #0
   1d528:      	suble	r8, r8, #255
   1d52c:      	asr	r10, r12, #8
   1d530:      	cmp	r8, #0
   1d534:      	add	r2, r8, #255
   1d538:      	movge	r2, r8
   1d53c:      	cmp	r0, #0
   1d540:      	suble	r0, r0, #255
   1d544:      	rsb	r3, r1, r2, asr #8
   1d548:      	cmp	r0, #0
   1d54c:      	add	r4, r0, #255
   1d550:      	mov	r2, r10
   1d554:      	movge	r4, r0
   1d558:      	mov	r0, r9
   1d55c:      	rsb	r5, r10, r4, asr #8
   1d560:      	str	r5, [sp]
   1d564:      	bl	0x178a4 <wlxs_region_intersect> @ imm = #-0x5cc8
   1d568:      	b	0x1d358 <wlxs_view_setup_transform+0x16c> @ imm = #-0x218
   1d56c:      	nop

0001d570 <wlxs_unlink_list>:
   1d570:      	push	{r4, r5, r6, lr}
   1d574:      	subs	r6, r0, #0
   1d578:      	beq	0x1d5f4 <wlxs_unlink_list+0x84> @ imm = #0x74
   1d57c:      	ldr	r5, [r6, #0x4]
   1d580:      	cmp	r5, #0
   1d584:      	beq	0x1d5dc <wlxs_unlink_list+0x6c> @ imm = #0x50
   1d588:      	cmp	r6, r5
   1d58c:      	ldr	r4, [r5, #0x4]
   1d590:      	bne	0x1d5ac <wlxs_unlink_list+0x3c> @ imm = #0x14
   1d594:      	pop	{r4, r5, r6, pc}
   1d598:      	cmp	r6, r4
   1d59c:      	ldr	r3, [r4, #0x4]
   1d5a0:      	popeq	{r4, r5, r6, pc}
   1d5a4:      	mov	r5, r4
   1d5a8:      	mov	r4, r3
   1d5ac:      	mov	r0, r5
   1d5b0:      	bl	0xc6d4 <wl_list_remove@plt> @ imm = #-0x10ee4
   1d5b4:      	mov	r0, r5
   1d5b8:      	bl	0xc590 <wl_list_init@plt> @ imm = #-0x11030
   1d5bc:      	cmp	r4, #0
   1d5c0:      	bne	0x1d598 <wlxs_unlink_list+0x28> @ imm = #-0x30
   1d5c4:      	ldr	r0, [pc, #0x48]         @ 0x1d614 <wlxs_unlink_list+0xa4>
   1d5c8:      	mov	r2, #27
   1d5cc:      	ldr	r1, [pc, #0x44]         @ 0x1d618 <wlxs_unlink_list+0xa8>
   1d5d0:      	add	r0, pc, r0
   1d5d4:      	add	r1, pc, r1
   1d5d8:      	bl	0x1ea54 <npe_abort>     @ imm = #0x1474
   1d5dc:      	ldr	r2, [pc, #0x38]         @ 0x1d61c <wlxs_unlink_list+0xac>
   1d5e0:      	ldr	r4, [pc, #0x38]         @ 0x1d620 <wlxs_unlink_list+0xb0>
   1d5e4:      	add	r0, pc, r2
   1d5e8:      	mov	r2, #27
   1d5ec:      	add	r1, pc, r4
   1d5f0:      	bl	0x1ea54 <npe_abort>     @ imm = #0x145c
   1d5f4:      	ldr	r5, [pc, #0x28]         @ 0x1d624 <wlxs_unlink_list+0xb4>
   1d5f8:      	mov	r2, #24
   1d5fc:      	ldr	r6, [pc, #0x24]         @ 0x1d628 <wlxs_unlink_list+0xb8>
   1d600:      	ldr	r12, [pc, #0x24]        @ 0x1d62c <wlxs_unlink_list+0xbc>
   1d604:      	add	r0, pc, r5
   1d608:      	add	r1, pc, r6
   1d60c:      	add	r3, pc, r12
   1d610:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x10f50
   1d614:      	andeq	r4, r0, r12, lsl #22
   1d618:      	andeq	r5, r0, r4, asr #2
   1d61c:      	andeq	r3, r0, r0, ror #19
   1d620:      	andeq	r5, r0, r12, lsr #2
   1d624:      	andeq	r5, r0, r12, lsl #2
   1d628:      	andeq	r5, r0, r0, lsl r1
   1d62c:      	andeq	r5, r0, r12, lsl r0

0001d630 <wlxs_array_remove_uint>:
   1d630:      	cmp	r0, #0
   1d634:      	push	{r4, r5, r6, lr}
   1d638:      	beq	0x1d690 <wlxs_array_remove_uint+0x60> @ imm = #0x50
   1d63c:      	ldr	r5, [r0]
   1d640:      	ldr	r6, [r0, #0x8]
   1d644:      	lsrs	r5, r5, #2
   1d648:      	beq	0x1d688 <wlxs_array_remove_uint+0x58> @ imm = #0x38
   1d64c:      	mov	r2, #0
   1d650:      	sub	r4, r6, #4
   1d654:      	mov	r3, r2
   1d658:      	ldr	r12, [r4, #0x4]!
   1d65c:      	cmp	r12, r1
   1d660:      	beq	0x1d670 <wlxs_array_remove_uint+0x40> @ imm = #0x8
   1d664:      	cmp	r3, r2
   1d668:      	strne	r12, [r6, r2, lsl #2]
   1d66c:      	add	r2, r2, #1
   1d670:      	add	r3, r3, #1
   1d674:      	cmp	r3, r5
   1d678:      	bne	0x1d658 <wlxs_array_remove_uint+0x28> @ imm = #-0x28
   1d67c:      	lsl	r2, r2, #2
   1d680:      	str	r2, [r0]
   1d684:      	pop	{r4, r5, r6, pc}
   1d688:      	mov	r2, r5
   1d68c:      	b	0x1d680 <wlxs_array_remove_uint+0x50> @ imm = #-0x14
   1d690:      	ldr	r0, [pc, #0x1c]         @ 0x1d6b4 <wlxs_array_remove_uint+0x84>
   1d694:      	mov	r2, #37
   1d698:      	ldr	r4, [pc, #0x18]         @ 0x1d6b8 <wlxs_array_remove_uint+0x88>
   1d69c:      	ldr	r6, [pc, #0x18]         @ 0x1d6bc <wlxs_array_remove_uint+0x8c>
   1d6a0:      	add	r1, pc, r0
   1d6a4:      	add	r3, r1, #20
   1d6a8:      	add	r0, pc, r4
   1d6ac:      	add	r1, pc, r6
   1d6b0:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x10ff0
   1d6b4:      	andeq	r4, r0, r8, lsl #31
   1d6b8:      	andeq	r5, r0, r12, ror r0
   1d6bc:      	andeq	r5, r0, r12, rrx

0001d6c0 <wlxs_array_contains_uint>:
   1d6c0:      	cmp	r0, #0
   1d6c4:      	push	{r3, lr}
   1d6c8:      	beq	0x1d720 <wlxs_array_contains_uint+0x60> @ imm = #0x50
   1d6cc:      	ldr	r3, [r0, #0x8]
   1d6d0:      	ldr	r0, [r0]
   1d6d4:      	add	r0, r3, r0
   1d6d8:      	cmp	r3, r0
   1d6dc:      	bhs	0x1d710 <wlxs_array_contains_uint+0x50> @ imm = #0x2c
   1d6e0:      	ldr	r2, [r3]
   1d6e4:      	cmp	r2, r1
   1d6e8:      	beq	0x1d718 <wlxs_array_contains_uint+0x58> @ imm = #0x28
   1d6ec:      	add	r3, r3, #4
   1d6f0:      	b	0x1d704 <wlxs_array_contains_uint+0x44> @ imm = #0xc
   1d6f4:      	ldr	r2, [r12]
   1d6f8:      	add	r3, r3, #4
   1d6fc:      	cmp	r2, r1
   1d700:      	beq	0x1d718 <wlxs_array_contains_uint+0x58> @ imm = #0x10
   1d704:      	cmp	r0, r3
   1d708:      	mov	r12, r3
   1d70c:      	bhi	0x1d6f4 <wlxs_array_contains_uint+0x34> @ imm = #-0x20
   1d710:      	mov	r0, #0
   1d714:      	pop	{r3, pc}
   1d718:      	mov	r0, #1
   1d71c:      	pop	{r3, pc}
   1d720:      	ldr	r1, [pc, #0x1c]         @ 0x1d744 <wlxs_array_contains_uint+0x84>
   1d724:      	mov	r2, #60
   1d728:      	ldr	r12, [pc, #0x18]        @ 0x1d748 <wlxs_array_contains_uint+0x88>
   1d72c:      	add	lr, pc, r1
   1d730:      	ldr	r1, [pc, #0x14]         @ 0x1d74c <wlxs_array_contains_uint+0x8c>
   1d734:      	add	r0, pc, r12
   1d738:      	add	r3, lr, #44
   1d73c:      	add	r1, pc, r1
   1d740:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x11080
   1d744:      	strdeq	r4, r5, [r0], -r12
   1d748:      	strdeq	r4, r5, [r0], -r0
   1d74c:      	ldrdeq	r4, r5, [r0], -r12

0001d750 <wlxs_array_remove_ptr>:
   1d750:      	cmp	r0, #0
   1d754:      	push	{r4, r5, r6, lr}
   1d758:      	beq	0x1d7b0 <wlxs_array_remove_ptr+0x60> @ imm = #0x50
   1d75c:      	ldr	r5, [r0]
   1d760:      	ldr	r6, [r0, #0x8]
   1d764:      	lsrs	r5, r5, #2
   1d768:      	beq	0x1d7a8 <wlxs_array_remove_ptr+0x58> @ imm = #0x38
   1d76c:      	mov	r2, #0
   1d770:      	sub	r4, r6, #4
   1d774:      	mov	r3, r2
   1d778:      	ldr	r12, [r4, #0x4]!
   1d77c:      	cmp	r12, r1
   1d780:      	beq	0x1d790 <wlxs_array_remove_ptr+0x40> @ imm = #0x8
   1d784:      	cmp	r3, r2
   1d788:      	strne	r12, [r6, r2, lsl #2]
   1d78c:      	add	r2, r2, #1
   1d790:      	add	r3, r3, #1
   1d794:      	cmp	r3, r5
   1d798:      	bne	0x1d778 <wlxs_array_remove_ptr+0x28> @ imm = #-0x28
   1d79c:      	lsl	r2, r2, #2
   1d7a0:      	str	r2, [r0]
   1d7a4:      	pop	{r4, r5, r6, pc}
   1d7a8:      	mov	r2, r5
   1d7ac:      	b	0x1d7a0 <wlxs_array_remove_ptr+0x50> @ imm = #-0x14
   1d7b0:      	ldr	r0, [pc, #0x1c]         @ 0x1d7d4 <wlxs_array_remove_ptr+0x84>
   1d7b4:      	mov	r2, #73
   1d7b8:      	ldr	r4, [pc, #0x18]         @ 0x1d7d8 <wlxs_array_remove_ptr+0x88>
   1d7bc:      	ldr	r6, [pc, #0x18]         @ 0x1d7dc <wlxs_array_remove_ptr+0x8c>
   1d7c0:      	add	r1, pc, r0
   1d7c4:      	add	r3, r1, #72
   1d7c8:      	add	r0, pc, r4
   1d7cc:      	add	r1, pc, r6
   1d7d0:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x11110
   1d7d4:      	andeq	r4, r0, r8, ror #28
   1d7d8:      	andeq	r4, r0, r12, asr pc
   1d7dc:      	andeq	r4, r0, r12, asr #30

0001d7e0 <wlxs_array_contains_ptr>:
   1d7e0:      	cmp	r0, #0
   1d7e4:      	push	{r3, lr}
   1d7e8:      	beq	0x1d840 <wlxs_array_contains_ptr+0x60> @ imm = #0x50
   1d7ec:      	ldr	r3, [r0, #0x8]
   1d7f0:      	ldr	r0, [r0]
   1d7f4:      	add	r0, r3, r0
   1d7f8:      	cmp	r3, r0
   1d7fc:      	bhs	0x1d830 <wlxs_array_contains_ptr+0x50> @ imm = #0x2c
   1d800:      	ldr	r2, [r3]
   1d804:      	cmp	r2, r1
   1d808:      	beq	0x1d838 <wlxs_array_contains_ptr+0x58> @ imm = #0x28
   1d80c:      	add	r3, r3, #4
   1d810:      	b	0x1d824 <wlxs_array_contains_ptr+0x44> @ imm = #0xc
   1d814:      	ldr	r2, [r12]
   1d818:      	add	r3, r3, #4
   1d81c:      	cmp	r2, r1
   1d820:      	beq	0x1d838 <wlxs_array_contains_ptr+0x58> @ imm = #0x10
   1d824:      	cmp	r0, r3
   1d828:      	mov	r12, r3
   1d82c:      	bhi	0x1d814 <wlxs_array_contains_ptr+0x34> @ imm = #-0x20
   1d830:      	mov	r0, #0
   1d834:      	pop	{r3, pc}
   1d838:      	mov	r0, #1
   1d83c:      	pop	{r3, pc}
   1d840:      	ldr	r1, [pc, #0x1c]         @ 0x1d864 <wlxs_array_contains_ptr+0x84>
   1d844:      	mov	r2, #96
   1d848:      	ldr	r12, [pc, #0x18]        @ 0x1d868 <wlxs_array_contains_ptr+0x88>
   1d84c:      	add	lr, pc, r1
   1d850:      	ldr	r1, [pc, #0x14]         @ 0x1d86c <wlxs_array_contains_ptr+0x8c>
   1d854:      	add	r0, pc, r12
   1d858:      	add	r3, lr, r2
   1d85c:      	add	r1, pc, r1
   1d860:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x111a0
   1d864:      	ldrdeq	r4, r5, [r0], -r12
   1d868:      	ldrdeq	r4, r5, [r0], -r0
   1d86c:      	strheq	r4, [r0], -r12

0001d870 <wlxs_array_find_ptr>:
   1d870:      	cmp	r0, #0
   1d874:      	push	{r3, lr}
   1d878:      	beq	0x1d8cc <wlxs_array_find_ptr+0x5c> @ imm = #0x4c
   1d87c:      	ldr	r12, [r0]
   1d880:      	ldr	r3, [r0, #0x8]
   1d884:      	lsrs	r12, r12, #2
   1d888:      	beq	0x1d8b8 <wlxs_array_find_ptr+0x48> @ imm = #0x28
   1d88c:      	ldr	r2, [r3]
   1d890:      	cmp	r2, r1
   1d894:      	movne	r0, #0
   1d898:      	bne	0x1d8ac <wlxs_array_find_ptr+0x3c> @ imm = #0xc
   1d89c:      	b	0x1d8c4 <wlxs_array_find_ptr+0x54> @ imm = #0x20
   1d8a0:      	ldr	r2, [r3, #0x4]!
   1d8a4:      	cmp	r2, r1
   1d8a8:      	beq	0x1d8c0 <wlxs_array_find_ptr+0x50> @ imm = #0x10
   1d8ac:      	add	r0, r0, #1
   1d8b0:      	cmp	r0, r12
   1d8b4:      	bne	0x1d8a0 <wlxs_array_find_ptr+0x30> @ imm = #-0x1c
   1d8b8:      	mvn	r0, #0
   1d8bc:      	pop	{r3, pc}
   1d8c0:      	pop	{r3, pc}
   1d8c4:      	mov	r0, #0
   1d8c8:      	pop	{r3, pc}
   1d8cc:      	ldr	r0, [pc, #0x1c]         @ 0x1d8f0 <wlxs_array_find_ptr+0x80>
   1d8d0:      	mov	r2, #109
   1d8d4:      	ldr	lr, [pc, #0x18]         @ 0x1d8f4 <wlxs_array_find_ptr+0x84>
   1d8d8:      	ldr	r12, [pc, #0x18]        @ 0x1d8f8 <wlxs_array_find_ptr+0x88>
   1d8dc:      	add	r1, pc, r0
   1d8e0:      	add	r3, r1, #120
   1d8e4:      	add	r0, pc, lr
   1d8e8:      	add	r1, pc, r12
   1d8ec:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x1122c
   1d8f0:      	andeq	r4, r0, r12, asr #26
   1d8f4:      	andeq	r4, r0, r0, asr #28
   1d8f8:      	andeq	r4, r0, r0, lsr lr

0001d8fc <wlxs_array_insert_ptr>:
   1d8fc:      	push	{r4, r5, r6, lr}
   1d900:      	subs	r5, r0, #0
   1d904:      	mov	r4, r1
   1d908:      	mov	r6, r2
   1d90c:      	beq	0x1d9d4 <wlxs_array_insert_ptr+0xd8> @ imm = #0xc0
   1d910:      	cmp	r1, #0
   1d914:      	blt	0x1d9b0 <wlxs_array_insert_ptr+0xb4> @ imm = #0x94
   1d918:      	mov	r1, #4
   1d91c:      	bl	0xc77c <wl_array_add@plt> @ imm = #-0x111a8
   1d920:      	cmp	r0, #0
   1d924:      	beq	0x1d9a0 <wlxs_array_insert_ptr+0xa4> @ imm = #0x74
   1d928:      	ldr	r3, [r5]
   1d92c:      	ldr	r0, [r5, #0x8]
   1d930:      	lsr	r12, r3, #2
   1d934:      	cmp	r4, r12
   1d938:      	bge	0x1d97c <wlxs_array_insert_ptr+0x80> @ imm = #0x3c
   1d93c:      	sub	r2, r12, #1
   1d940:      	cmp	r4, r2
   1d944:      	addge	r4, r0, r4, lsl #2
   1d948:      	bge	0x1d974 <wlxs_array_insert_ptr+0x78> @ imm = #0x24
   1d94c:      	add	r1, r4, #1
   1d950:      	sub	lr, r12, #-1073741823
   1d954:      	rsb	r3, r4, lr
   1d958:      	lsl	r12, r1, #2
   1d95c:      	sub	r4, r12, #4
   1d960:      	lsl	r2, r3, #2
   1d964:      	add	r4, r0, r4
   1d968:      	add	r0, r0, r12
   1d96c:      	mov	r1, r4
   1d970:      	bl	0xc974 <memmove@plt>    @ imm = #-0x11004
   1d974:      	str	r6, [r4]
   1d978:      	pop	{r4, r5, r6, pc}
   1d97c:      	ldr	r5, [pc, #0x74]         @ 0x1d9f8 <wlxs_array_insert_ptr+0xfc>
   1d980:      	mov	r2, #131
   1d984:      	ldr	r0, [pc, #0x70]         @ 0x1d9fc <wlxs_array_insert_ptr+0x100>
   1d988:      	ldr	r1, [pc, #0x70]         @ 0x1da00 <wlxs_array_insert_ptr+0x104>
   1d98c:      	add	r6, pc, r5
   1d990:      	add	r0, pc, r0
   1d994:      	add	r3, r6, #140
   1d998:      	add	r1, pc, r1
   1d99c:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x112dc
   1d9a0:      	ldr	r2, [pc, #0x5c]         @ 0x1da04 <wlxs_array_insert_ptr+0x108>
   1d9a4:      	mov	r1, #127
   1d9a8:      	add	r0, pc, r2
   1d9ac:      	bl	0x1e97c <oom_abort>     @ imm = #0xfc8
   1d9b0:      	ldr	lr, [pc, #0x50]         @ 0x1da08 <wlxs_array_insert_ptr+0x10c>
   1d9b4:      	mov	r2, #126
   1d9b8:      	ldr	r12, [pc, #0x4c]        @ 0x1da0c <wlxs_array_insert_ptr+0x110>
   1d9bc:      	ldr	r4, [pc, #0x4c]         @ 0x1da10 <wlxs_array_insert_ptr+0x114>
   1d9c0:      	add	r3, pc, lr
   1d9c4:      	add	r0, pc, r12
   1d9c8:      	add	r3, r3, #140
   1d9cc:      	add	r1, pc, r4
   1d9d0:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x11310
   1d9d4:      	ldr	r5, [pc, #0x38]         @ 0x1da14 <wlxs_array_insert_ptr+0x118>
   1d9d8:      	mov	r2, #125
   1d9dc:      	ldr	r0, [pc, #0x34]         @ 0x1da18 <wlxs_array_insert_ptr+0x11c>
   1d9e0:      	ldr	r1, [pc, #0x34]         @ 0x1da1c <wlxs_array_insert_ptr+0x120>
   1d9e4:      	add	r6, pc, r5
   1d9e8:      	add	r0, pc, r0
   1d9ec:      	add	r3, r6, #140
   1d9f0:      	add	r1, pc, r1
   1d9f4:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x11334
   1d9f8:      	muleq	r0, r12, r12
   1d9fc:      	muleq	r0, r12, sp
   1da00:      	andeq	r4, r0, r0, lsl #27
   1da04:      	andeq	r4, r0, r0, ror sp
   1da08:      	andeq	r4, r0, r8, ror #24
   1da0c:      	andeq	r4, r0, r12, asr #15
   1da10:      	andeq	r4, r0, r12, asr #26
   1da14:      	andeq	r4, r0, r4, asr #24
   1da18:      	andeq	r4, r0, r12, lsr sp
   1da1c:      	andeq	r4, r0, r8, lsr #26

0001da20 <wlxs_array_append_ptr>:
   1da20:      	cmp	r0, #0
   1da24:      	push	{r4, lr}
   1da28:      	mov	r4, r1
   1da2c:      	beq	0x1da54 <wlxs_array_append_ptr+0x34> @ imm = #0x20
   1da30:      	mov	r1, #4
   1da34:      	bl	0xc77c <wl_array_add@plt> @ imm = #-0x112c0
   1da38:      	cmp	r0, #0
   1da3c:      	strne	r4, [r0]
   1da40:      	popne	{r4, pc}
   1da44:      	ldr	r0, [pc, #0x2c]         @ 0x1da78 <wlxs_array_append_ptr+0x58>
   1da48:      	mov	r1, #145
   1da4c:      	add	r0, pc, r0
   1da50:      	bl	0x1e97c <oom_abort>     @ imm = #0xf24
   1da54:      	ldr	r3, [pc, #0x20]         @ 0x1da7c <wlxs_array_append_ptr+0x5c>
   1da58:      	mov	r2, #144
   1da5c:      	ldr	r4, [pc, #0x1c]         @ 0x1da80 <wlxs_array_append_ptr+0x60>
   1da60:      	ldr	r12, [pc, #0x1c]        @ 0x1da84 <wlxs_array_append_ptr+0x64>
   1da64:      	add	r1, pc, r3
   1da68:      	add	r3, r1, #164
   1da6c:      	add	r0, pc, r4
   1da70:      	add	r1, pc, r12
   1da74:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x113b4
   1da78:      	andeq	r4, r0, r12, asr #25
   1da7c:      	andeq	r4, r0, r4, asr #23
   1da80:      	strheq	r4, [r0], -r8
   1da84:      	andeq	r4, r0, r8, lsr #25

0001da88 <wlxs_array_swap>:
   1da88:      	subs	r12, r0, #0
   1da8c:      	mov	r3, r1
   1da90:      	push	{r4, lr}
   1da94:      	sub	sp, sp, #16
   1da98:      	beq	0x1dac8 <wlxs_array_swap+0x40> @ imm = #0x28
   1da9c:      	cmp	r1, #0
   1daa0:      	beq	0x1daec <wlxs_array_swap+0x64> @ imm = #0x44
   1daa4:      	ldm	r12, {r0, r1, r2}
   1daa8:      	add	r4, sp, #4
   1daac:      	stm	r4, {r0, r1, r2}
   1dab0:      	ldm	r3, {r0, r1, r2}
   1dab4:      	stm	r12, {r0, r1, r2}
   1dab8:      	ldm	r4, {r0, r1, r2}
   1dabc:      	stm	r3, {r0, r1, r2}
   1dac0:      	add	sp, sp, #16
   1dac4:      	pop	{r4, pc}
   1dac8:      	ldr	r2, [pc, #0x40]         @ 0x1db10 <wlxs_array_swap+0x88>
   1dacc:      	ldr	r4, [pc, #0x40]         @ 0x1db14 <wlxs_array_swap+0x8c>
   1dad0:      	ldr	r1, [pc, #0x40]         @ 0x1db18 <wlxs_array_swap+0x90>
   1dad4:      	add	r3, pc, r2
   1dad8:      	add	r0, pc, r4
   1dadc:      	mov	r2, #152
   1dae0:      	add	r3, r3, #188
   1dae4:      	add	r1, pc, r1
   1dae8:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x11428
   1daec:      	ldr	r0, [pc, #0x28]         @ 0x1db1c <wlxs_array_swap+0x94>
   1daf0:      	mov	r2, #153
   1daf4:      	ldr	lr, [pc, #0x24]         @ 0x1db20 <wlxs_array_swap+0x98>
   1daf8:      	ldr	r12, [pc, #0x24]        @ 0x1db24 <wlxs_array_swap+0x9c>
   1dafc:      	add	r1, pc, r0
   1db00:      	add	r3, r1, #188
   1db04:      	add	r0, pc, lr
   1db08:      	add	r1, pc, r12
   1db0c:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x1144c
   1db10:      	andeq	r4, r0, r4, asr r11
   1db14:      	andeq	r4, r0, r12, asr #24
   1db18:      	andeq	r4, r0, r4, lsr r12
   1db1c:      	andeq	r4, r0, r12, lsr #22
   1db20:      	andeq	r4, r0, r4, lsr #1
   1db24:      	andeq	r4, r0, r0, lsl r12

0001db28 <wlxs_checked_list_length>:
   1db28:      	subs	r2, r0, #0
   1db2c:      	push	{r3, lr}
   1db30:      	beq	0x1db84 <wlxs_checked_list_length+0x5c> @ imm = #0x4c
   1db34:      	ldr	r3, [r2, #0x4]
   1db38:      	cmp	r3, #0
   1db3c:      	beq	0x1db6c <wlxs_checked_list_length+0x44> @ imm = #0x28
   1db40:      	cmp	r2, r3
   1db44:      	mov	r0, #0
   1db48:      	beq	0x1db68 <wlxs_checked_list_length+0x40> @ imm = #0x18
   1db4c:      	ldr	r3, [r3, #0x4]
   1db50:      	add	r0, r0, #1
   1db54:      	cmp	r3, #0
   1db58:      	beq	0x1db6c <wlxs_checked_list_length+0x44> @ imm = #0xc
   1db5c:      	cmp	r2, r3
   1db60:      	bne	0x1db4c <wlxs_checked_list_length+0x24> @ imm = #-0x1c
   1db64:      	pop	{r3, pc}
   1db68:      	pop	{r3, pc}
   1db6c:      	ldr	r0, [pc, #0x34]         @ 0x1dba8 <wlxs_checked_list_length+0x80>
   1db70:      	mov	r2, #167
   1db74:      	ldr	r1, [pc, #0x30]         @ 0x1dbac <wlxs_checked_list_length+0x84>
   1db78:      	add	r0, pc, r0
   1db7c:      	add	r1, pc, r1
   1db80:      	bl	0x1ea54 <npe_abort>     @ imm = #0xecc
   1db84:      	ldr	r12, [pc, #0x24]        @ 0x1dbb0 <wlxs_checked_list_length+0x88>
   1db88:      	mov	r2, #163
   1db8c:      	ldr	r3, [pc, #0x20]         @ 0x1dbb4 <wlxs_checked_list_length+0x8c>
   1db90:      	ldr	r1, [pc, #0x20]         @ 0x1dbb8 <wlxs_checked_list_length+0x90>
   1db94:      	add	lr, pc, r12
   1db98:      	add	r0, pc, r3
   1db9c:      	add	r3, lr, #204
   1dba0:      	add	r1, pc, r1
   1dba4:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x114e4
   1dba8:      	andeq	r3, r0, r12, asr #8
   1dbac:      	muleq	r0, r12, r11
   1dbb0:      	muleq	r0, r4, r10
   1dbb4:      	andeq	r4, r0, r8, ror r11
   1dbb8:      	andeq	r4, r0, r8, ror r11
   1dbbc:      	ldr	r3, [r0]
   1dbc0:      	ldr	r0, [r1]
   1dbc4:      	rsb	r0, r0, r3
   1dbc8:      	bx	lr

0001dbcc <key_compare_str>:
   1dbcc:      	cmp	r1, #0
   1dbd0:      	cmpne	r0, #0
   1dbd4:      	push	{r3, lr}
   1dbd8:      	beq	0x1dbec <key_compare_str+0x20> @ imm = #0xc
   1dbdc:      	bl	0xcaf4 <strcmp@plt>     @ imm = #-0x110f0
   1dbe0:      	rsbs	r0, r0, #1
   1dbe4:      	movlo	r0, #0
   1dbe8:      	pop	{r3, pc}
   1dbec:      	ldr	r0, [pc, #0x18]         @ 0x1dc0c <key_compare_str+0x40>
   1dbf0:      	mov	r2, #31
   1dbf4:      	ldr	r1, [pc, #0x14]         @ 0x1dc10 <key_compare_str+0x44>
   1dbf8:      	ldr	r3, [pc, #0x14]         @ 0x1dc14 <key_compare_str+0x48>
   1dbfc:      	add	r0, pc, r0
   1dc00:      	add	r1, pc, r1
   1dc04:      	add	r3, pc, r3
   1dc08:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x11548
   1dc0c:      	andeq	r4, r0, r4, lsr r12
   1dc10:      	andeq	r4, r0, r8, asr r12
   1dc14:      	andeq	r4, r0, r12, lsr r11

0001dc18 <key_compare_immediate>:
   1dc18:      	subs	r3, r1, r0
   1dc1c:      	rsbs	r0, r3, #0
   1dc20:      	adcs	r0, r0, r3
   1dc24:      	bx	lr
   1dc28:      	add	r1, r0, r1
   1dc2c:      	mov	r3, r0
   1dc30:      	cmp	r0, r1
   1dc34:      	beq	0x1dc60 <key_compare_immediate+0x48> @ imm = #0x24
   1dc38:      	ldrb	r0, [r3], #1
   1dc3c:      	eor	r2, r2, r0
   1dc40:      	cmp	r3, r1
   1dc44:      	lsl	r12, r2, #4
   1dc48:      	add	r0, r12, r2, lsl #1
   1dc4c:      	add	r12, r0, r2
   1dc50:      	add	r0, r12, r2, lsl #7
   1dc54:      	add	r12, r0, r2, lsl #8
   1dc58:      	add	r2, r12, r2, lsl #24
   1dc5c:      	bne	0x1dc38 <key_compare_immediate+0x20> @ imm = #-0x2c
   1dc60:      	mov	r0, r2
   1dc64:      	bx	lr

0001dc68 <hash_str>:
   1dc68:      	push	{r4, lr}
   1dc6c:      	mov	r4, r0
   1dc70:      	bl	0xc7d0 <strlen@plt>     @ imm = #-0x114a8
   1dc74:      	add	r2, r4, r0
   1dc78:      	movw	r0, #0x9dc5
   1dc7c:      	cmp	r4, r2
   1dc80:      	movt	r0, #0x811c
   1dc84:      	beq	0x1dcb4 <hash_str+0x4c> @ imm = #0x28
   1dc88:      	ldrb	r3, [r4], #1
   1dc8c:      	eor	r1, r0, r3
   1dc90:      	cmp	r4, r2
   1dc94:      	lsl	r0, r1, #4
   1dc98:      	add	r12, r0, r1, lsl #1
   1dc9c:      	add	lr, r12, r1
   1dca0:      	add	r3, lr, r1, lsl #7
   1dca4:      	add	r0, r3, r1, lsl #8
   1dca8:      	add	r0, r0, r1, lsl #24
   1dcac:      	bne	0x1dc88 <hash_str+0x20> @ imm = #-0x2c
   1dcb0:      	pop	{r4, pc}
   1dcb4:      	pop	{r4, pc}

0001dcb8 <ht_init_size>:
   1dcb8:      	push	{r3, r4, r5, r6, r7, r8, r9, lr}
   1dcbc:      	mov	r8, r2
   1dcc0:      	ldr	r2, [pc, #0x84]         @ 0x1dd4c <ht_init_size+0x94>
   1dcc4:      	mov	r4, r0
   1dcc8:      	mov	r9, r1
   1dccc:      	mov	r7, r3
   1dcd0:      	mov	r0, #1
   1dcd4:      	mov	r1, #28
   1dcd8:      	add	r2, pc, r2
   1dcdc:      	mov	r3, #138
   1dce0:      	bl	0x1eb6c <wcalloc_real>  @ imm = #0xe84
   1dce4:      	ldr	r5, [pc, #0x64]         @ 0x1dd50 <ht_init_size+0x98>
   1dce8:      	mov	r6, r0
   1dcec:      	add	r0, pc, r5
   1dcf0:      	add	r12, r0, #12
   1dcf4:      	add	r5, r0, #120
   1dcf8:      	b	0x1dd04 <ht_init_size+0x4c> @ imm = #0x4
   1dcfc:      	cmp	r12, r5
   1dd00:      	beq	0x1dd44 <ht_init_size+0x8c> @ imm = #0x3c
   1dd04:      	ldr	lr, [r12, #0x4]!
   1dd08:      	cmp	r4, lr
   1dd0c:      	bhi	0x1dcfc <ht_init_size+0x44> @ imm = #-0x18
   1dd10:      	ldr	r3, [pc, #0x3c]         @ 0x1dd54 <ht_init_size+0x9c>
   1dd14:      	mov	r0, lr
   1dd18:      	mov	r1, #4
   1dd1c:      	str	r9, [r6]
   1dd20:      	add	r2, pc, r3
   1dd24:      	mov	r3, #146
   1dd28:      	str	r8, [r6, #0x4]
   1dd2c:      	str	r7, [r6, #0x8]
   1dd30:      	str	lr, [r6, #0x10]
   1dd34:      	bl	0x1eb6c <wcalloc_real>  @ imm = #0xe30
   1dd38:      	str	r0, [r6, #0x18]
   1dd3c:      	mov	r0, r6
   1dd40:      	pop	{r3, r4, r5, r6, r7, r8, r9, pc}
   1dd44:      	mov	lr, #1610612741
   1dd48:      	b	0x1dd10 <ht_init_size+0x58> @ imm = #-0x40
   1dd4c:      	andeq	r4, r0, r0, lsl #23
   1dd50:      	andeq	r4, r0, r4, asr r10
   1dd54:      	andeq	r4, r0, r8, lsr r11

0001dd58 <ht_set>:
   1dd58:      	push	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
   1dd5c:      	subs	r7, r0, #0
   1dd60:      	sub	sp, sp, #28
   1dd64:      	str	r1, [sp, #0x8]
   1dd68:      	str	r2, [sp, #0xc]
   1dd6c:      	beq	0x1dfb8 <ht_set+0x260>  @ imm = #0x244
   1dd70:      	ldr	r2, [r7, #0xc]
   1dd74:      	vmov.f32	s15, #7.500000e-01
   1dd78:      	ldr	r3, [r7, #0x10]
   1dd7c:      	vmov	s12, r2
   1dd80:      	str	r2, [sp, #0x4]
   1dd84:      	vmov	s0, r3
   1dd88:      	str	r3, [sp]
   1dd8c:      	vcvt.f32.u32	s13, s12
   1dd90:      	vcvt.f32.u32	s14, s0
   1dd94:      	vdiv.f32	s14, s13, s14
   1dd98:      	vcmpe.f32	s14, s15
   1dd9c:      	vmrs	APSR_nzcv, fpscr
   1dda0:      	bgt	0x1dea4 <ht_set+0x14c>  @ imm = #0xfc
   1dda4:      	ldr	r5, [r7, #0x4]
   1dda8:      	cmp	r5, #0
   1ddac:      	beq	0x1dfa8 <ht_set+0x250>  @ imm = #0x1f4
   1ddb0:      	ldr	r0, [sp, #0x8]
   1ddb4:      	blx	r5
   1ddb8:      	mov	r5, r0
   1ddbc:      	mov	r0, r5
   1ddc0:      	ldr	r1, [r7, #0x10]
   1ddc4:      	bl	0x1ef70 <wlxs_timestamp+0x298> @ imm = #0x11a4
   1ddc8:      	ldr	r12, [r7, #0x18]
   1ddcc:      	ldr	r4, [r12, r1, lsl #2]
   1ddd0:      	mov	r11, r1
   1ddd4:      	cmp	r4, #0
   1ddd8:      	beq	0x1de5c <ht_set+0x104>  @ imm = #0x7c
   1dddc:      	ldr	r6, [sp, #0x8]
   1dde0:      	b	0x1ddf0 <ht_set+0x98>   @ imm = #0x8
   1dde4:      	ldr	r4, [r4]
   1dde8:      	cmp	r4, #0
   1ddec:      	beq	0x1de5c <ht_set+0x104>  @ imm = #0x68
   1ddf0:      	ldr	r10, [r4, #0x4]
   1ddf4:      	cmp	r10, r5
   1ddf8:      	bne	0x1dde4 <ht_set+0x8c>   @ imm = #-0x1c
   1ddfc:      	ldr	r9, [r7]
   1de00:      	ldr	r0, [r4, #0x8]
   1de04:      	cmp	r9, #0
   1de08:      	beq	0x1de4c <ht_set+0xf4>   @ imm = #0x3c
   1de0c:      	mov	r1, r6
   1de10:      	blx	r9
   1de14:      	cmp	r0, #0
   1de18:      	beq	0x1dde4 <ht_set+0x8c>   @ imm = #-0x3c
   1de1c:      	ldr	r7, [r7, #0x8]
   1de20:      	ldr	r0, [r4, #0x8]
   1de24:      	cmp	r7, #0
   1de28:      	ldr	r1, [r4, #0xc]
   1de2c:      	beq	0x1de34 <ht_set+0xdc>   @ imm = #0x0
   1de30:      	blx	r7
   1de34:      	ldr	r0, [sp, #0x8]
   1de38:      	ldr	r11, [sp, #0xc]
   1de3c:      	str	r0, [r4, #0x8]
   1de40:      	str	r11, [r4, #0xc]
   1de44:      	add	sp, sp, #28
   1de48:      	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}
   1de4c:      	subs	r2, r6, r0
   1de50:      	rsbs	r8, r2, #0
   1de54:      	adcs	r0, r8, r2
   1de58:      	b	0x1de14 <ht_set+0xbc>   @ imm = #-0x4c
   1de5c:      	ldr	lr, [pc, #0x178]        @ 0x1dfdc <ht_set+0x284>
   1de60:      	mov	r2, #205
   1de64:      	mov	r0, #16
   1de68:      	add	r1, pc, lr
   1de6c:      	bl	0x1eb90 <wmalloc_real>  @ imm = #0xd1c
   1de70:      	ldr	r1, [sp, #0x8]
   1de74:      	ldr	r12, [sp, #0xc]
   1de78:      	ldr	r3, [r7, #0x18]
   1de7c:      	ldr	r6, [r7, #0xc]
   1de80:      	str	r1, [r0, #0x8]
   1de84:      	str	r12, [r0, #0xc]
   1de88:      	ldr	r1, [r3, r11, lsl #2]
   1de8c:      	stm	r0, {r1, r5}
   1de90:      	add	r5, r6, #1
   1de94:      	str	r0, [r3, r11, lsl #2]
   1de98:      	str	r5, [r7, #0xc]
   1de9c:      	add	sp, sp, #28
   1dea0:      	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}
   1dea4:      	ldr	r1, [pc, #0x134]        @ 0x1dfe0 <ht_set+0x288>
   1dea8:      	add	r6, r3, #1
   1deac:      	add	r0, pc, r1
   1deb0:      	add	r8, r0, #12
   1deb4:      	add	r4, r0, #120
   1deb8:      	b	0x1dec4 <ht_set+0x16c>  @ imm = #0x4
   1debc:      	cmp	r8, r4
   1dec0:      	beq	0x1dfb0 <ht_set+0x258>  @ imm = #0xe8
   1dec4:      	ldr	r5, [r8, #0x4]!
   1dec8:      	cmp	r6, r5
   1decc:      	bhi	0x1debc <ht_set+0x164>  @ imm = #-0x18
   1ded0:      	ldr	r9, [pc, #0x10c]        @ 0x1dfe4 <ht_set+0x28c>
   1ded4:      	mov	r3, #157
   1ded8:      	mov	r0, r5
   1dedc:      	mov	r1, #4
   1dee0:      	add	r2, pc, r9
   1dee4:      	bl	0x1eb6c <wcalloc_real>  @ imm = #0xc80
   1dee8:      	ldm	sp, {r2, r3}
   1deec:      	cmp	r2, #0
   1def0:      	cmpne	r3, #0
   1def4:      	ldreq	r2, [r7, #0x18]
   1def8:      	streq	r2, [sp, #0x10]
   1defc:      	mov	r11, r0
   1df00:      	beq	0x1df80 <ht_set+0x228>  @ imm = #0x78
   1df04:      	ldr	r10, [r7, #0x18]
   1df08:      	mov	r12, #0
   1df0c:      	str	r7, [sp, #0x14]
   1df10:      	mov	r8, r12
   1df14:      	mov	r6, r12
   1df18:      	mov	r7, r12
   1df1c:      	str	r10, [sp, #0x10]
   1df20:      	sub	r10, r10, #4
   1df24:      	ldr	r4, [r10, #0x4]!
   1df28:      	cmp	r4, #0
   1df2c:      	bne	0x1df38 <ht_set+0x1e0>  @ imm = #0x4
   1df30:      	b	0x1df64 <ht_set+0x20c>  @ imm = #0x2c
   1df34:      	mov	r4, r9
   1df38:      	ldr	r9, [r4]
   1df3c:      	mov	r1, r5
   1df40:      	ldr	r0, [r4, #0x4]
   1df44:      	add	r7, r7, #1
   1df48:      	str	r6, [r4]
   1df4c:      	bl	0x1ef70 <wlxs_timestamp+0x298> @ imm = #0x101c
   1df50:      	cmp	r9, #0
   1df54:      	ldr	r2, [r11, r1, lsl #2]
   1df58:      	str	r2, [r4]
   1df5c:      	str	r4, [r11, r1, lsl #2]
   1df60:      	bne	0x1df34 <ht_set+0x1dc>  @ imm = #-0x34
   1df64:      	ldr	lr, [sp, #0x4]
   1df68:      	add	r8, r8, #1
   1df6c:      	ldr	r3, [sp]
   1df70:      	cmp	lr, r7
   1df74:      	cmphi	r3, r8
   1df78:      	bhi	0x1df24 <ht_set+0x1cc>  @ imm = #-0x5c
   1df7c:      	ldr	r7, [sp, #0x14]
   1df80:      	ldr	r0, [sp, #0x10]
   1df84:      	bl	0xc728 <free@plt>       @ imm = #-0x11864
   1df88:      	str	r5, [r7, #0x10]
   1df8c:      	ldr	r5, [r7, #0x4]
   1df90:      	ldr	r1, [r7, #0x14]
   1df94:      	cmp	r5, #0
   1df98:      	str	r11, [r7, #0x18]
   1df9c:      	add	r0, r1, #1
   1dfa0:      	str	r0, [r7, #0x14]
   1dfa4:      	bne	0x1ddb0 <ht_set+0x58>   @ imm = #-0x1fc
   1dfa8:      	ldr	r5, [sp, #0x8]
   1dfac:      	b	0x1ddbc <ht_set+0x64>   @ imm = #-0x1f8
   1dfb0:      	mov	r5, #1610612741
   1dfb4:      	b	0x1ded0 <ht_set+0x178>  @ imm = #-0xec
   1dfb8:      	ldr	r10, [pc, #0x28]        @ 0x1dfe8 <ht_set+0x290>
   1dfbc:      	mov	r2, #189
   1dfc0:      	ldr	r8, [pc, #0x24]         @ 0x1dfec <ht_set+0x294>
   1dfc4:      	ldr	r4, [pc, #0x24]         @ 0x1dff0 <ht_set+0x298>
   1dfc8:      	add	r9, pc, r10
   1dfcc:      	add	r0, pc, r8
   1dfd0:      	add	r3, r9, #128
   1dfd4:      	add	r1, pc, r4
   1dfd8:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x11918
   1dfdc:      	strdeq	r4, r5, [r0], -r0
   1dfe0:      	muleq	r0, r4, r8
   1dfe4:      	andeq	r4, r0, r8, ror r9
   1dfe8:      	andeq	r4, r0, r8, ror r7
   1dfec:      	muleq	r0, r8, r8
   1dff0:      	andeq	r4, r0, r4, lsl #17

0001dff4 <ht_clear>:
   1dff4:      	push	{r4, r5, r6, r7, r8, r9, r10, lr}
   1dff8:      	subs	r7, r0, #0
   1dffc:      	beq	0x1e088 <ht_clear+0x94> @ imm = #0x84
   1e000:      	ldr	r9, [r7, #0x10]
   1e004:      	ldr	r10, [r7, #0xc]
   1e008:      	cmp	r10, #0
   1e00c:      	cmpne	r9, #0
   1e010:      	movne	r5, #0
   1e014:      	movne	r8, r5
   1e018:      	beq	0x1e07c <ht_clear+0x88> @ imm = #0x5c
   1e01c:      	ldr	r3, [r7, #0x18]
   1e020:      	add	r6, r3, r8, lsl #2
   1e024:      	ldr	r1, [r3, r8, lsl #2]
   1e028:      	cmp	r1, #0
   1e02c:      	bne	0x1e038 <ht_clear+0x44> @ imm = #0x4
   1e030:      	b	0x1e06c <ht_clear+0x78> @ imm = #0x34
   1e034:      	mov	r1, r4
   1e038:      	ldr	r2, [r7, #0x8]
   1e03c:      	ldr	r4, [r1]
   1e040:      	cmp	r2, #0
   1e044:      	ldr	r0, [r1, #0x8]
   1e048:      	ldr	r1, [r1, #0xc]
   1e04c:      	beq	0x1e054 <ht_clear+0x60> @ imm = #0x0
   1e050:      	blx	r2
   1e054:      	ldr	r0, [r6]
   1e058:      	add	r5, r5, #1
   1e05c:      	bl	0xc728 <free@plt>       @ imm = #-0x1193c
   1e060:      	cmp	r4, #0
   1e064:      	str	r4, [r6]
   1e068:      	bne	0x1e034 <ht_clear+0x40> @ imm = #-0x3c
   1e06c:      	add	r8, r8, #1
   1e070:      	cmp	r10, r5
   1e074:      	cmphi	r9, r8
   1e078:      	bhi	0x1e01c <ht_clear+0x28> @ imm = #-0x64
   1e07c:      	mov	r0, #0
   1e080:      	str	r0, [r7, #0xc]
   1e084:      	pop	{r4, r5, r6, r7, r8, r9, r10, pc}
   1e088:      	ldr	r4, [pc, #0x1c]         @ 0x1e0ac <ht_clear+0xb8>
   1e08c:      	mov	r2, #224
   1e090:      	ldr	r6, [pc, #0x18]         @ 0x1e0b0 <ht_clear+0xbc>
   1e094:      	ldr	r7, [pc, #0x18]         @ 0x1e0b4 <ht_clear+0xc0>
   1e098:      	add	r5, pc, r4
   1e09c:      	add	r0, pc, r6
   1e0a0:      	add	r3, r5, #136
   1e0a4:      	add	r1, pc, r7
   1e0a8:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x119e8
   1e0ac:      	andeq	r4, r0, r8, lsr #13
   1e0b0:      	andeq	r4, r0, r8, asr #15
   1e0b4:      	strheq	r4, [r0], -r4

0001e0b8 <ht_destroy>:
   1e0b8:      	push	{r4, lr}
   1e0bc:      	subs	r4, r0, #0
   1e0c0:      	popeq	{r4, pc}
   1e0c4:      	bl	0x1dff4 <ht_clear>      @ imm = #-0xd8
   1e0c8:      	ldr	r0, [r4, #0x18]
   1e0cc:      	bl	0xc728 <free@plt>       @ imm = #-0x119ac
   1e0d0:      	mov	r0, r4
   1e0d4:      	pop	{r4, lr}
   1e0d8:      	b	0xc728 <free@plt>       @ imm = #-0x119b8

0001e0dc <ht_size>:
   1e0dc:      	cmp	r0, #0
   1e0e0:      	push	{r3, lr}
   1e0e4:      	beq	0x1e0f0 <ht_size+0x14>  @ imm = #0x4
   1e0e8:      	ldr	r0, [r0, #0xc]
   1e0ec:      	pop	{r3, pc}
   1e0f0:      	ldr	r3, [pc, #0x1c]         @ 0x1e114 <ht_size+0x38>
   1e0f4:      	movw	r2, #0x102
   1e0f8:      	ldr	r0, [pc, #0x18]         @ 0x1e118 <ht_size+0x3c>
   1e0fc:      	ldr	r12, [pc, #0x18]        @ 0x1e11c <ht_size+0x40>
   1e100:      	add	r1, pc, r3
   1e104:      	add	r3, r1, #148
   1e108:      	add	r0, pc, r0
   1e10c:      	add	r1, pc, r12
   1e110:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x11a50
   1e114:      	andeq	r4, r0, r0, asr #12
   1e118:      	andeq	r4, r0, r12, asr r7
   1e11c:      	andeq	r4, r0, r12, asr #14

0001e120 <ht_exists>:
   1e120:      	push	{r4, r5, r6, r7, r8, lr}
   1e124:      	subs	r6, r0, #0
   1e128:      	mov	r7, r1
   1e12c:      	mov	r8, r2
   1e130:      	beq	0x1e1d0 <ht_exists+0xb0> @ imm = #0x98
   1e134:      	ldr	r3, [r6, #0x4]
   1e138:      	cmp	r3, #0
   1e13c:      	moveq	r5, r1
   1e140:      	beq	0x1e150 <ht_exists+0x30> @ imm = #0x8
   1e144:      	mov	r0, r1
   1e148:      	blx	r3
   1e14c:      	mov	r5, r0
   1e150:      	mov	r0, r5
   1e154:      	ldr	r1, [r6, #0x10]
   1e158:      	bl	0x1ef70 <wlxs_timestamp+0x298> @ imm = #0xe10
   1e15c:      	ldr	r0, [r6, #0x18]
   1e160:      	ldr	r4, [r0, r1, lsl #2]
   1e164:      	cmp	r4, #0
   1e168:      	bne	0x1e17c <ht_exists+0x5c> @ imm = #0xc
   1e16c:      	b	0x1e1c8 <ht_exists+0xa8> @ imm = #0x54
   1e170:      	ldr	r4, [r4]
   1e174:      	cmp	r4, #0
   1e178:      	beq	0x1e1c8 <ht_exists+0xa8> @ imm = #0x48
   1e17c:      	ldr	r1, [r4, #0x4]
   1e180:      	cmp	r1, r5
   1e184:      	bne	0x1e170 <ht_exists+0x50> @ imm = #-0x1c
   1e188:      	ldr	r2, [r6]
   1e18c:      	ldr	r0, [r4, #0x8]
   1e190:      	cmp	r2, #0
   1e194:      	beq	0x1e1b8 <ht_exists+0x98> @ imm = #0x1c
   1e198:      	mov	r1, r7
   1e19c:      	blx	r2
   1e1a0:      	cmp	r0, #0
   1e1a4:      	beq	0x1e170 <ht_exists+0x50> @ imm = #-0x3c
   1e1a8:      	cmp	r8, #0
   1e1ac:      	ldrne	r3, [r4, #0xc]
   1e1b0:      	strne	r3, [r8]
   1e1b4:      	pop	{r4, r5, r6, r7, r8, pc}
   1e1b8:      	subs	r3, r7, r0
   1e1bc:      	rsbs	r12, r3, #0
   1e1c0:      	adcs	r0, r12, r3
   1e1c4:      	b	0x1e1a0 <ht_exists+0x80> @ imm = #-0x2c
   1e1c8:      	mov	r0, #0
   1e1cc:      	pop	{r4, r5, r6, r7, r8, pc}
   1e1d0:      	ldr	r4, [pc, #0x1c]         @ 0x1e1f4 <ht_exists+0xd4>
   1e1d4:      	mov	r2, #276
   1e1d8:      	ldr	r6, [pc, #0x18]         @ 0x1e1f8 <ht_exists+0xd8>
   1e1dc:      	ldr	r7, [pc, #0x18]         @ 0x1e1fc <ht_exists+0xdc>
   1e1e0:      	add	r5, pc, r4
   1e1e4:      	add	r0, pc, r6
   1e1e8:      	add	r3, r5, #156
   1e1ec:      	add	r1, pc, r7
   1e1f0:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x11b30
   1e1f4:      	andeq	r4, r0, r0, ror #10
   1e1f8:      	andeq	r4, r0, r0, lsl #13
   1e1fc:      	andeq	r4, r0, r12, ror #12

0001e200 <ht_get>:
   1e200:      	cmp	r0, #0
   1e204:      	str	lr, [sp, #-0x4]!
   1e208:      	sub	sp, sp, #12
   1e20c:      	beq	0x1e22c <ht_get+0x2c>   @ imm = #0x18
   1e210:      	add	r2, sp, #8
   1e214:      	mov	r3, #0
   1e218:      	str	r3, [r2, #-0x4]!
   1e21c:      	bl	0x1e120 <ht_exists>     @ imm = #-0x104
   1e220:      	ldr	r0, [sp, #0x4]
   1e224:      	add	sp, sp, #12
   1e228:      	ldr	pc, [sp], #4
   1e22c:      	ldr	r0, [pc, #0x1c]         @ 0x1e250 <ht_get+0x50>
   1e230:      	movw	r2, #0x10a
   1e234:      	ldr	r12, [pc, #0x18]        @ 0x1e254 <ht_get+0x54>
   1e238:      	ldr	lr, [pc, #0x18]         @ 0x1e258 <ht_get+0x58>
   1e23c:      	add	r1, pc, r0
   1e240:      	add	r3, r1, #168
   1e244:      	add	r0, pc, r12
   1e248:      	add	r1, pc, lr
   1e24c:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x11b8c
   1e250:      	andeq	r4, r0, r4, lsl #10
   1e254:      	andeq	r4, r0, r0, lsr #12
   1e258:      	andeq	r4, r0, r0, lsl r6

0001e25c <ht_remove>:
   1e25c:      	push	{r3, r4, r5, r6, r7, lr}
   1e260:      	subs	r6, r0, #0
   1e264:      	mov	r7, r1
   1e268:      	beq	0x1e340 <ht_remove+0xe4> @ imm = #0xd0
   1e26c:      	ldr	r3, [r6, #0x4]
   1e270:      	cmp	r3, #0
   1e274:      	moveq	r5, r1
   1e278:      	beq	0x1e288 <ht_remove+0x2c> @ imm = #0x8
   1e27c:      	mov	r0, r1
   1e280:      	blx	r3
   1e284:      	mov	r5, r0
   1e288:      	mov	r0, r5
   1e28c:      	ldr	r1, [r6, #0x10]
   1e290:      	bl	0x1ef70 <wlxs_timestamp+0x298> @ imm = #0xcd8
   1e294:      	ldr	r0, [r6, #0x18]
   1e298:      	ldr	r3, [r0, r1, lsl #2]
   1e29c:      	add	r4, r0, r1, lsl #2
   1e2a0:      	cmp	r3, #0
   1e2a4:      	bne	0x1e2bc <ht_remove+0x60> @ imm = #0x10
   1e2a8:      	pop	{r3, r4, r5, r6, r7, pc}
   1e2ac:      	ldr	r4, [r4]
   1e2b0:      	ldr	r3, [r4]
   1e2b4:      	cmp	r3, #0
   1e2b8:      	beq	0x1e33c <ht_remove+0xe0> @ imm = #0x7c
   1e2bc:      	ldr	r2, [r3, #0x4]
   1e2c0:      	cmp	r2, r5
   1e2c4:      	bne	0x1e2ac <ht_remove+0x50> @ imm = #-0x20
   1e2c8:      	ldr	r12, [r6]
   1e2cc:      	ldr	r0, [r3, #0x8]
   1e2d0:      	cmp	r12, #0
   1e2d4:      	beq	0x1e32c <ht_remove+0xd0> @ imm = #0x50
   1e2d8:      	mov	r1, r7
   1e2dc:      	blx	r12
   1e2e0:      	cmp	r0, #0
   1e2e4:      	beq	0x1e2ac <ht_remove+0x50> @ imm = #-0x40
   1e2e8:      	ldr	r2, [r6, #0x8]
   1e2ec:      	ldr	r5, [r4]
   1e2f0:      	cmp	r2, #0
   1e2f4:      	ldr	r0, [r5, #0x8]
   1e2f8:      	moveq	r2, r5
   1e2fc:      	ldr	r1, [r5, #0xc]
   1e300:      	beq	0x1e30c <ht_remove+0xb0> @ imm = #0x4
   1e304:      	blx	r2
   1e308:      	ldr	r2, [r4]
   1e30c:      	ldr	r12, [r2]
   1e310:      	mov	r0, r5
   1e314:      	str	r12, [r4]
   1e318:      	bl	0xc728 <free@plt>       @ imm = #-0x11bf8
   1e31c:      	ldr	r0, [r6, #0xc]
   1e320:      	sub	r1, r0, #1
   1e324:      	str	r1, [r6, #0xc]
   1e328:      	pop	{r3, r4, r5, r6, r7, pc}
   1e32c:      	subs	r1, r7, r0
   1e330:      	rsbs	lr, r1, #0
   1e334:      	adcs	r0, lr, r1
   1e338:      	b	0x1e2e0 <ht_remove+0x84> @ imm = #-0x60
   1e33c:      	pop	{r3, r4, r5, r6, r7, pc}
   1e340:      	ldr	r4, [pc, #0x1c]         @ 0x1e364 <ht_remove+0x108>
   1e344:      	mov	r2, #300
   1e348:      	ldr	r6, [pc, #0x18]         @ 0x1e368 <ht_remove+0x10c>
   1e34c:      	ldr	r7, [pc, #0x18]         @ 0x1e36c <ht_remove+0x110>
   1e350:      	add	r5, pc, r4
   1e354:      	add	r0, pc, r6
   1e358:      	add	r3, r5, #176
   1e35c:      	add	r1, pc, r7
   1e360:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x11ca0
   1e364:      	strdeq	r4, r5, [r0], -r0
   1e368:      	andeq	r4, r0, r0, lsl r5
   1e36c:      	strdeq	r4, r5, [r0], -r12
   1e370:      	push	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
   1e374:      	subs	r8, r0, #0
   1e378:      	sub	sp, sp, #12
   1e37c:      	mov	r4, r1
   1e380:      	beq	0x1e4ec <ht_remove+0x290> @ imm = #0x164
   1e384:      	ldr	r6, [r8, #0x10]
   1e388:      	movw	r3, #0x14f
   1e38c:      	ldr	r2, [pc, #0x1a4]        @ 0x1e538 <ht_remove+0x2dc>
   1e390:      	mov	r1, #4
   1e394:      	ldr	r7, [r8, #0xc]
   1e398:      	mov	r9, #0
   1e39c:      	add	r2, pc, r2
   1e3a0:      	mov	r0, r6
   1e3a4:      	bl	0x1eb6c <wcalloc_real>  @ imm = #0x7c0
   1e3a8:      	ldr	r3, [r8, #0xc]
   1e3ac:      	cmp	r7, #0
   1e3b0:      	cmpne	r6, #0
   1e3b4:      	mov	r5, r0
   1e3b8:      	ldr	r0, [r8, #0x10]
   1e3bc:      	str	r3, [r4, #0xc]
   1e3c0:      	str	r0, [sp, #0x4]
   1e3c4:      	stm	r4, {r0, r3, r9}
   1e3c8:      	beq	0x1e458 <ht_remove+0x1fc> @ imm = #0x88
   1e3cc:      	ldr	r11, [r8, #0x18]
   1e3d0:      	mov	lr, r9
   1e3d4:      	mov	r10, r9
   1e3d8:      	ldr	r2, [r11, r9]
   1e3dc:      	cmp	r2, #0
   1e3e0:      	beq	0x1e44c <ht_remove+0x1f0> @ imm = #0x64
   1e3e4:      	ldr	r0, [r5, r9]
   1e3e8:      	rsb	r12, lr, #1
   1e3ec:      	mov	r3, lr
   1e3f0:      	add	r12, r12, r0
   1e3f4:      	ldr	r2, [r2]
   1e3f8:      	add	r0, r12, r3
   1e3fc:      	add	r3, r3, #1
   1e400:      	cmp	r2, #0
   1e404:      	rsb	r1, lr, r3
   1e408:      	bne	0x1e3f4 <ht_remove+0x198> @ imm = #-0x1c
   1e40c:      	ldr	lr, [r4, #0x8]
   1e410:      	str	r0, [r5, r9]
   1e414:      	cmp	r1, lr
   1e418:      	strhi	r1, [r4, #0x8]
   1e41c:      	ldr	r12, [r4, #0xc]
   1e420:      	add	r10, r10, #1
   1e424:      	add	r9, r9, #4
   1e428:      	cmp	r1, r12
   1e42c:      	strlo	r1, [r4, #0xc]
   1e430:      	cmp	r7, r3
   1e434:      	cmphi	r6, r10
   1e438:      	bls	0x1e458 <ht_remove+0x1fc> @ imm = #0x18
   1e43c:      	ldr	r2, [r11, r9]
   1e440:      	mov	lr, r3
   1e444:      	cmp	r2, #0
   1e448:      	bne	0x1e3e4 <ht_remove+0x188> @ imm = #-0x6c
   1e44c:      	mov	r3, lr
   1e450:      	mov	r1, r2
   1e454:      	b	0x1e41c <ht_remove+0x1c0> @ imm = #-0x40
   1e458:      	ldr	r9, [pc, #0xdc]         @ 0x1e53c <ht_remove+0x2e0>
   1e45c:      	mov	r0, r5
   1e460:      	ldr	r1, [sp, #0x4]
   1e464:      	mov	r2, #4
   1e468:      	add	r3, pc, r9
   1e46c:      	bl	0xc4b8 <qsort@plt>      @ imm = #-0x11fbc
   1e470:      	ldr	r6, [r8, #0x10]
   1e474:      	tst	r6, #1
   1e478:      	beq	0x1e510 <ht_remove+0x2b4> @ imm = #0x90
   1e47c:      	ldr	r7, [r4, #0x4]
   1e480:      	vldr	s0, [r4]
   1e484:      	vcvt.f32.u32	s14, s0
   1e488:      	add	r2, r6, #7
   1e48c:      	lsr	r11, r6, #1
   1e490:      	cmp	r7, #0
   1e494:      	vmov	s13, r7
   1e498:      	lsl	r3, r7, #4
   1e49c:      	lsl	r0, r2, #2
   1e4a0:      	ldr	r1, [r5, r11, lsl #2]
   1e4a4:      	str	r3, [r4, #0x14]
   1e4a8:      	addne	r3, r0, r3
   1e4ac:      	ldr	r8, [r8, #0x14]
   1e4b0:      	vmovne	s0, r3
   1e4b4:      	str	r0, [r4, #0x18]
   1e4b8:      	vcvt.f32.u32	s15, s13
   1e4bc:      	str	r1, [r4, #0x10]
   1e4c0:      	mov	r0, r5
   1e4c4:      	str	r8, [r4, #0x24]
   1e4c8:      	vdiv.f32	s14, s15, s14
   1e4cc:      	vldreq	s15, [pc, #96]          @ 0x1e534 <ht_remove+0x2d8>
   1e4d0:      	vstr	s14, [r4, #28]
   1e4d4:      	vcvtne.f32.u32	s14, s0
   1e4d8:      	vdivne.f32	s15, s14, s15
   1e4dc:      	vstr	s15, [r4, #32]
   1e4e0:      	add	sp, sp, #12
   1e4e4:      	pop	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
   1e4e8:      	b	0xc728 <free@plt>       @ imm = #-0x11dc8
   1e4ec:      	ldr	r10, [pc, #0x4c]        @ 0x1e540 <ht_remove+0x2e4>
   1e4f0:      	movw	r2, #0x149
   1e4f4:      	ldr	r6, [pc, #0x48]         @ 0x1e544 <ht_remove+0x2e8>
   1e4f8:      	ldr	r7, [pc, #0x48]         @ 0x1e548 <ht_remove+0x2ec>
   1e4fc:      	add	r9, pc, r10
   1e500:      	add	r0, pc, r6
   1e504:      	add	r3, r9, #188
   1e508:      	add	r1, pc, r7
   1e50c:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x11e4c
   1e510:      	ldr	r4, [pc, #0x34]         @ 0x1e54c <ht_remove+0x2f0>
   1e514:      	mov	r2, #364
   1e518:      	ldr	lr, [pc, #0x30]         @ 0x1e550 <ht_remove+0x2f4>
   1e51c:      	ldr	r12, [pc, #0x30]        @ 0x1e554 <ht_remove+0x2f8>
   1e520:      	add	r5, pc, r4
   1e524:      	add	r0, pc, lr
   1e528:      	add	r3, r5, #188
   1e52c:      	add	r1, pc, r12
   1e530:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x11e70
   1e534:      	andeq	r0, r0, r0
   1e538:      	strheq	r4, [r0], -r12
   1e53c:      	<unknown>
   1e540:      	andeq	r4, r0, r4, asr #4
   1e544:      	andeq	r4, r0, r4, ror #6
   1e548:      	andeq	r4, r0, r0, asr r3
   1e54c:      	andeq	r4, r0, r0, lsr #4
   1e550:      	andeq	r4, r0, r4, asr #6
   1e554:      	andeq	r4, r0, r12, lsr #6
   1e558:      	push	{r4, r5, lr}
   1e55c:      	sub	sp, sp, #92
   1e560:      	mov	r4, r0
   1e564:      	mov	r5, r2
   1e568:      	mov	r0, r1
   1e56c:      	add	r1, sp, #48
   1e570:      	bl	0x1e370 <ht_remove+0x114> @ imm = #-0x208
   1e574:      	mov	r2, r5
   1e578:      	ldr	r5, [sp, #0x30]
   1e57c:      	vldr	s12, [sp, #52]
   1e580:      	vcvt.f32.u32	s13, s12
   1e584:      	add	r1, sp, #56
   1e588:      	vldr	s14, [sp, #80]
   1e58c:      	ldr	r3, [sp, #0x54]
   1e590:      	vmov	s0, r5
   1e594:      	mov	r0, r4
   1e598:      	ldm	r1, {r1, r12, lr}
   1e59c:      	vstr	s12, [sp, #16]
   1e5a0:      	str	r5, [sp, #0xc]
   1e5a4:      	str	r3, [sp, #0x28]
   1e5a8:      	vcvt.f32.u32	s15, s0
   1e5ac:      	str	r12, [sp, #0x14]
   1e5b0:      	ldr	r12, [pc, #0x28]        @ 0x1e5e0 <ht_remove+0x384>
   1e5b4:      	str	r1, [sp, #0x18]
   1e5b8:      	str	lr, [sp, #0x8]
   1e5bc:      	add	r1, pc, r12
   1e5c0:      	vdiv.f32	s15, s13, s15
   1e5c4:      	vcvt.f64.f32	d17, s14
   1e5c8:      	vcvt.f64.f32	d16, s15
   1e5cc:      	vstr	d17, [sp, #32]
   1e5d0:      	vstr	d16, [sp]
   1e5d4:      	bl	0xc8e4 <fprintf@plt>    @ imm = #-0x11cf8
   1e5d8:      	add	sp, sp, #92
   1e5dc:      	pop	{r4, r5, pc}
   1e5e0:      	andeq	r4, r0, r0, asr #5

0001e5e4 <ht_foreach>:
   1e5e4:      	push	{r4, r5, r6, r7, r8, r9, r10, lr}
   1e5e8:      	subs	r8, r0, #0
   1e5ec:      	mov	r6, r1
   1e5f0:      	beq	0x1e658 <ht_foreach+0x74> @ imm = #0x60
   1e5f4:      	ldr	r9, [r8, #0x10]
   1e5f8:      	ldr	r10, [r8, #0xc]
   1e5fc:      	cmp	r9, #0
   1e600:      	cmpne	r10, #0
   1e604:      	popeq	{r4, r5, r6, r7, r8, r9, r10, pc}
   1e608:      	mov	r5, #0
   1e60c:      	mov	r7, r5
   1e610:      	ldr	r3, [r8, #0x18]
   1e614:      	ldr	r1, [r3, r7, lsl #2]
   1e618:      	cmp	r1, #0
   1e61c:      	bne	0x1e628 <ht_foreach+0x44> @ imm = #0x4
   1e620:      	b	0x1e644 <ht_foreach+0x60> @ imm = #0x1c
   1e624:      	mov	r1, r4
   1e628:      	ldr	r4, [r1]
   1e62c:      	add	r5, r5, #1
   1e630:      	ldr	r0, [r1, #0x8]
   1e634:      	ldr	r1, [r1, #0xc]
   1e638:      	blx	r6
   1e63c:      	cmp	r4, #0
   1e640:      	bne	0x1e624 <ht_foreach+0x40> @ imm = #-0x24
   1e644:      	add	r7, r7, #1
   1e648:      	cmp	r10, r5
   1e64c:      	cmphi	r9, r7
   1e650:      	bhi	0x1e610 <ht_foreach+0x2c> @ imm = #-0x48
   1e654:      	pop	{r4, r5, r6, r7, r8, r9, r10, pc}
   1e658:      	ldr	r0, [pc, #0x1c]         @ 0x1e67c <ht_foreach+0x98>
   1e65c:      	movw	r2, #0x183
   1e660:      	ldr	r5, [pc, #0x18]         @ 0x1e680 <ht_foreach+0x9c>
   1e664:      	ldr	r6, [pc, #0x18]         @ 0x1e684 <ht_foreach+0xa0>
   1e668:      	add	r4, pc, r0
   1e66c:      	add	r3, r4, #204
   1e670:      	add	r0, pc, r5
   1e674:      	add	r1, pc, r6
   1e678:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x11fb8
   1e67c:      	ldrdeq	r4, r5, [r0], -r8
   1e680:      	strdeq	r4, r5, [r0], -r4
   1e684:      	andeq	r4, r0, r4, ror #3

0001e688 <ht_iterate>:
   1e688:      	cmp	r0, #0
   1e68c:      	push	{r3, lr}
   1e690:      	beq	0x1e6e4 <ht_iterate+0x5c> @ imm = #0x4c
   1e694:      	ldr	r2, [r0, #0x18]
   1e698:      	cmp	r2, #0
   1e69c:      	beq	0x1e6d4 <ht_iterate+0x4c> @ imm = #0x30
   1e6a0:      	ldr	r1, [r0, #0x10]
   1e6a4:      	cmp	r1, #0
   1e6a8:      	beq	0x1e6d4 <ht_iterate+0x4c> @ imm = #0x24
   1e6ac:      	ldr	r3, [r2]
   1e6b0:      	cmp	r3, #0
   1e6b4:      	beq	0x1e6c8 <ht_iterate+0x40> @ imm = #0xc
   1e6b8:      	b	0x1e6dc <ht_iterate+0x54> @ imm = #0x1c
   1e6bc:      	ldr	r0, [r2, #0x4]!
   1e6c0:      	cmp	r0, #0
   1e6c4:      	popne	{r3, pc}
   1e6c8:      	add	r3, r3, #1
   1e6cc:      	cmp	r3, r1
   1e6d0:      	bne	0x1e6bc <ht_iterate+0x34> @ imm = #-0x1c
   1e6d4:      	mov	r0, #0
   1e6d8:      	pop	{r3, pc}
   1e6dc:      	mov	r0, r3
   1e6e0:      	pop	{r3, pc}
   1e6e4:      	ldr	r0, [pc, #0x1c]         @ 0x1e708 <ht_iterate+0x80>
   1e6e8:      	movw	r2, #0x1a1
   1e6ec:      	ldr	lr, [pc, #0x18]         @ 0x1e70c <ht_iterate+0x84>
   1e6f0:      	ldr	r1, [pc, #0x18]         @ 0x1e710 <ht_iterate+0x88>
   1e6f4:      	add	r12, pc, r0
   1e6f8:      	add	r3, r12, #216
   1e6fc:      	add	r0, pc, lr
   1e700:      	add	r1, pc, r1
   1e704:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x12044
   1e708:      	andeq	r4, r0, r12, asr #32
   1e70c:      	andeq	r4, r0, r8, ror #2
   1e710:      	andeq	r4, r0, r8, asr r1

0001e714 <ht_next_key>:
   1e714:      	push	{r4, r5, r6, r7, r8, lr}
   1e718:      	subs	r8, r0, #0
   1e71c:      	mov	r5, r1
   1e720:      	beq	0x1e7a4 <ht_next_key+0x90> @ imm = #0x7c
   1e724:      	ldr	r3, [r1]
   1e728:      	cmp	r3, #0
   1e72c:      	beq	0x1e79c <ht_next_key+0x88> @ imm = #0x68
   1e730:      	ldr	r4, [r3]
   1e734:      	ldr	r7, [r3, #0x8]
   1e738:      	cmp	r4, #0
   1e73c:      	beq	0x1e74c <ht_next_key+0x38> @ imm = #0x8
   1e740:      	str	r4, [r5]
   1e744:      	mov	r0, r7
   1e748:      	pop	{r4, r5, r6, r7, r8, pc}
   1e74c:      	ldr	r6, [r8, #0x10]
   1e750:      	ldr	r0, [r3, #0x4]
   1e754:      	mov	r1, r6
   1e758:      	bl	0x1ef70 <wlxs_timestamp+0x298> @ imm = #0x810
   1e75c:      	add	r0, r1, #1
   1e760:      	cmp	r6, r0
   1e764:      	bls	0x1e740 <ht_next_key+0x2c> @ imm = #-0x2c
   1e768:      	ldr	r1, [r8, #0x18]
   1e76c:      	add	r2, r1, r0, lsl #2
   1e770:      	ldr	r4, [r1, r0, lsl #2]
   1e774:      	cmp	r4, #0
   1e778:      	bne	0x1e740 <ht_next_key+0x2c> @ imm = #-0x40
   1e77c:      	add	r0, r0, #1
   1e780:      	cmp	r6, r0
   1e784:      	bls	0x1e740 <ht_next_key+0x2c> @ imm = #-0x4c
   1e788:      	ldr	r12, [r2, #0x4]!
   1e78c:      	cmp	r12, #0
   1e790:      	beq	0x1e77c <ht_next_key+0x68> @ imm = #-0x1c
   1e794:      	mov	r4, r12
   1e798:      	b	0x1e740 <ht_next_key+0x2c> @ imm = #-0x60
   1e79c:      	mov	r7, r3
   1e7a0:      	b	0x1e744 <ht_next_key+0x30> @ imm = #-0x64
   1e7a4:      	ldr	r4, [pc, #0x1c]         @ 0x1e7c8 <ht_next_key+0xb4>
   1e7a8:      	movw	r2, #0x1a9
   1e7ac:      	ldr	r6, [pc, #0x18]         @ 0x1e7cc <ht_next_key+0xb8>
   1e7b0:      	ldr	r7, [pc, #0x18]         @ 0x1e7d0 <ht_next_key+0xbc>
   1e7b4:      	add	r5, pc, r4
   1e7b8:      	add	r0, pc, r6
   1e7bc:      	add	r3, r5, #228
   1e7c0:      	add	r1, pc, r7
   1e7c4:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x12104
   1e7c8:      	andeq	r3, r0, r12, lsl #31
   1e7cc:      	andeq	r4, r0, r12, lsr #1
   1e7d0:      	muleq	r0, r8, r0

0001e7d4 <wlxs_log_install>:
   1e7d4:      	ldr	r2, [pc, #0x64]         @ 0x1e840 <wlxs_log_install+0x6c>
   1e7d8:      	push	{r3, lr}
   1e7dc:      	add	r1, pc, r2
   1e7e0:      	subs	r3, r0, #0
   1e7e4:      	ldr	r0, [r1]
   1e7e8:      	beq	0x1e7f8 <wlxs_log_install+0x24> @ imm = #0x8
   1e7ec:      	ldr	r12, [r3]
   1e7f0:      	cmp	r12, #0
   1e7f4:      	beq	0x1e820 <wlxs_log_install+0x4c> @ imm = #0x24
   1e7f8:      	ldr	r2, [pc, #0x44]         @ 0x1e844 <wlxs_log_install+0x70>
   1e7fc:      	cmp	r0, #0
   1e800:      	add	r1, pc, r2
   1e804:      	str	r3, [r1]
   1e808:      	popeq	{r3, pc}
   1e80c:      	ldr	r3, [r0, #0x4]
   1e810:      	cmp	r3, #0
   1e814:      	popeq	{r3, pc}
   1e818:      	blx	r3
   1e81c:      	pop	{r3, pc}
   1e820:      	ldr	r0, [pc, #0x20]         @ 0x1e848 <wlxs_log_install+0x74>
   1e824:      	mov	r2, #52
   1e828:      	ldr	lr, [pc, #0x1c]         @ 0x1e84c <wlxs_log_install+0x78>
   1e82c:      	ldr	r12, [pc, #0x1c]        @ 0x1e850 <wlxs_log_install+0x7c>
   1e830:      	add	r0, pc, r0
   1e834:      	add	r1, pc, lr
   1e838:      	add	r3, pc, r12
   1e83c:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x1217c
   1e840:      	andeq	sp, r0, r0, ror #12
   1e844:      	andeq	sp, r0, r12, lsr r6
   1e848:      	andeq	r4, r0, r4, ror #1
   1e84c:      	andeq	r4, r0, r0, lsl r1
   1e850:      	andeq	r4, r0, r8, asr #1

0001e854 <wlxs_log_cleanup>:
   1e854:      	mov	r0, #0
   1e858:      	b	0x1e7d4 <wlxs_log_install> @ imm = #-0x8c

0001e85c <wlxs_vlog>:
   1e85c:      	ldr	r12, [pc, #0x38]        @ 0x1e89c <wlxs_vlog+0x40>
   1e860:      	mov	r3, r2
   1e864:      	push	{r4, r5, r6, lr}
   1e868:      	add	r12, pc, r12
   1e86c:      	mov	r6, r0
   1e870:      	mov	r5, r1
   1e874:      	ldr	r0, [r12]
   1e878:      	cmp	r0, #0
   1e87c:      	popeq	{r4, r5, r6, pc}
   1e880:      	ldr	r4, [r0]
   1e884:      	cmp	r4, #0
   1e888:      	popeq	{r4, r5, r6, pc}
   1e88c:      	mov	r1, r6
   1e890:      	mov	r2, r5
   1e894:      	blx	r4
   1e898:      	pop	{r4, r5, r6, pc}
   1e89c:      	ldrdeq	sp, lr, [r0], -r4

0001e8a0 <wlxs_log>:
   1e8a0:      	push	{r1, r2, r3}
   1e8a4:      	str	lr, [sp, #-0x4]!
   1e8a8:      	sub	sp, sp, #8
   1e8ac:      	add	r2, sp, #16
   1e8b0:      	ldr	r1, [sp, #0xc]
   1e8b4:      	str	r2, [sp, #0x4]
   1e8b8:      	bl	0x1e85c <wlxs_vlog>     @ imm = #-0x64
   1e8bc:      	add	sp, sp, #8
   1e8c0:      	ldr	lr, [sp], #4
   1e8c4:      	add	sp, sp, #12
   1e8c8:      	bx	lr

0001e8cc <wlxs_log_info>:
   1e8cc:      	mov	r2, r1
   1e8d0:      	mov	r1, r0
   1e8d4:      	mov	r0, #2
   1e8d8:      	b	0x1e85c <wlxs_vlog>     @ imm = #-0x84

0001e8dc <wlxs_log_error>:
   1e8dc:      	mov	r2, r1
   1e8e0:      	mov	r1, r0
   1e8e4:      	mov	r0, #0
   1e8e8:      	b	0x1e85c <wlxs_vlog>     @ imm = #-0x94
   1e8ec:      	subs	r2, r1, #0
   1e8f0:      	mov	r3, #0
   1e8f4:      	push	{r4, r5, r6, r7}
   1e8f8:      	strb	r3, [r0]
   1e8fc:      	beq	0x1e974 <wlxs_log_error+0x98> @ imm = #0x70
   1e900:      	movw	r7, #0xcccd
   1e904:      	movt	r7, #0xcccc
   1e908:      	mov	r4, r0
   1e90c:      	mov	r1, #1
   1e910:      	umull	r3, r12, r7, r2
   1e914:      	mov	r6, r1
   1e918:      	mov	r3, r1
   1e91c:      	add	r1, r1, #1
   1e920:      	lsr	r12, r12, #3
   1e924:      	add	r5, r12, r12, lsl #2
   1e928:      	sub	r5, r2, r5, lsl #1
   1e92c:      	subs	r2, r12, #0
   1e930:      	add	r12, r5, #48
   1e934:      	uxtb	r5, r12
   1e938:      	strb	r5, [r4, #0x1]!
   1e93c:      	bne	0x1e910 <wlxs_log_error+0x34> @ imm = #-0x34
   1e940:      	add	r7, r0, r3
   1e944:      	b	0x1e94c <wlxs_log_error+0x70> @ imm = #0x0
   1e948:      	ldrb	r5, [r7, #-0x1]!
   1e94c:      	ldrb	r4, [r0, r2]
   1e950:      	strb	r4, [r0, r3]
   1e954:      	sub	r3, r3, #1
   1e958:      	strb	r5, [r0, r2]
   1e95c:      	add	r2, r2, #1
   1e960:      	cmp	r2, r3
   1e964:      	blt	0x1e948 <wlxs_log_error+0x6c> @ imm = #-0x24
   1e968:      	mov	r0, r6
   1e96c:      	pop	{r4, r5, r6, r7}
   1e970:      	bx	lr
   1e974:      	mov	r6, r2
   1e978:      	b	0x1e968 <wlxs_log_error+0x8c> @ imm = #-0x18

0001e97c <oom_abort>:
   1e97c:      	push	{r4, r5, r6, lr}
   1e980:      	mov	r5, r1
   1e984:      	ldr	r1, [pc, #0xb8]         @ 0x1ea44 <oom_abort+0xc8>
   1e988:      	mov	r4, r0
   1e98c:      	sub	sp, sp, #16
   1e990:      	mov	r0, #2
   1e994:      	add	r1, pc, r1
   1e998:      	mov	r2, #23
   1e99c:      	bl	0xc740 <write@plt>      @ imm = #-0x12264
   1e9a0:      	cmp	r4, #0
   1e9a4:      	beq	0x1ea28 <oom_abort+0xac> @ imm = #0x7c
   1e9a8:      	cmp	r5, #0
   1e9ac:      	bne	0x1ea2c <oom_abort+0xb0> @ imm = #0x78
   1e9b0:      	add	r6, sp, #4
   1e9b4:      	strb	r5, [sp, #0x5]
   1e9b8:      	mov	r5, #1
   1e9bc:      	mov	r3, #48
   1e9c0:      	strb	r3, [sp, #0x4]
   1e9c4:      	ldr	r2, [pc, #0x7c]         @ 0x1ea48 <oom_abort+0xcc>
   1e9c8:      	mov	r0, #2
   1e9cc:      	add	r1, pc, r2
   1e9d0:      	mov	r2, #7
   1e9d4:      	bl	0xc740 <write@plt>      @ imm = #-0x1229c
   1e9d8:      	mov	r0, r4
   1e9dc:      	bl	0xc7d0 <strlen@plt>     @ imm = #-0x12214
   1e9e0:      	mov	r1, r4
   1e9e4:      	ldr	r4, [pc, #0x60]         @ 0x1ea4c <oom_abort+0xd0>
   1e9e8:      	mov	r2, r0
   1e9ec:      	mov	r0, #2
   1e9f0:      	bl	0xc740 <write@plt>      @ imm = #-0x122b8
   1e9f4:      	ldr	r12, [pc, #0x54]        @ 0x1ea50 <oom_abort+0xd4>
   1e9f8:      	mov	r2, #1
   1e9fc:      	mov	r0, #2
   1ea00:      	add	r1, pc, r12
   1ea04:      	bl	0xc740 <write@plt>      @ imm = #-0x122cc
   1ea08:      	mov	r1, r6
   1ea0c:      	mov	r2, r5
   1ea10:      	mov	r0, #2
   1ea14:      	bl	0xc740 <write@plt>      @ imm = #-0x122dc
   1ea18:      	mov	r0, #2
   1ea1c:      	add	r1, pc, r4
   1ea20:      	mov	r2, #4
   1ea24:      	bl	0xc740 <write@plt>      @ imm = #-0x122ec
   1ea28:      	bl	0xc500 <abort@plt>      @ imm = #-0x12530
   1ea2c:      	add	r6, sp, #4
   1ea30:      	mov	r1, r5
   1ea34:      	mov	r0, r6
   1ea38:      	bl	0x1e8ec <wlxs_log_error+0x10> @ imm = #-0x154
   1ea3c:      	mov	r5, r0
   1ea40:      	b	0x1e9c4 <oom_abort+0x48> @ imm = #-0x84
   1ea44:      	strheq	r3, [r0], -r8
   1ea48:      	strheq	r3, [r0], -r12
   1ea4c:      	andeq	r3, r0, r8, ror pc
   1ea50:      	muleq	r0, r0, pc

0001ea54 <npe_abort>:
   1ea54:      	ldr	r3, [pc, #0xfc]         @ 0x1eb58 <npe_abort+0x104>
   1ea58:      	push	{r4, r5, r6, r7, lr}
   1ea5c:      	add	r7, pc, r3
   1ea60:      	mov	r4, r1
   1ea64:      	sub	sp, sp, #20
   1ea68:      	mov	r5, r0
   1ea6c:      	mov	r6, r2
   1ea70:      	add	r1, r7, #24
   1ea74:      	mov	r0, #2
   1ea78:      	mov	r2, #32
   1ea7c:      	bl	0xc740 <write@plt>      @ imm = #-0x12344
   1ea80:      	cmp	r4, #0
   1ea84:      	beq	0x1eaf4 <npe_abort+0xa0> @ imm = #0x68
   1ea88:      	cmp	r6, #0
   1ea8c:      	bne	0x1eb40 <npe_abort+0xec> @ imm = #0xac
   1ea90:      	add	r7, sp, #4
   1ea94:      	strb	r6, [sp, #0x5]
   1ea98:      	mov	r6, #1
   1ea9c:      	mov	r0, #48
   1eaa0:      	strb	r0, [sp, #0x4]
   1eaa4:      	ldr	r2, [pc, #0xb0]         @ 0x1eb5c <npe_abort+0x108>
   1eaa8:      	mov	r0, #2
   1eaac:      	add	r1, pc, r2
   1eab0:      	mov	r2, #7
   1eab4:      	bl	0xc740 <write@plt>      @ imm = #-0x1237c
   1eab8:      	mov	r0, r4
   1eabc:      	bl	0xc7d0 <strlen@plt>     @ imm = #-0x122f4
   1eac0:      	mov	r1, r4
   1eac4:      	mov	r2, r0
   1eac8:      	mov	r0, #2
   1eacc:      	bl	0xc740 <write@plt>      @ imm = #-0x12394
   1ead0:      	ldr	r12, [pc, #0x88]        @ 0x1eb60 <npe_abort+0x10c>
   1ead4:      	mov	r2, #1
   1ead8:      	mov	r0, #2
   1eadc:      	add	r1, pc, r12
   1eae0:      	bl	0xc740 <write@plt>      @ imm = #-0x123a8
   1eae4:      	mov	r1, r7
   1eae8:      	mov	r2, r6
   1eaec:      	mov	r0, #2
   1eaf0:      	bl	0xc740 <write@plt>      @ imm = #-0x123b8
   1eaf4:      	cmp	r5, #0
   1eaf8:      	beq	0x1eb28 <npe_abort+0xd4> @ imm = #0x28
   1eafc:      	ldr	lr, [pc, #0x60]         @ 0x1eb64 <npe_abort+0x110>
   1eb00:      	mov	r0, #2
   1eb04:      	mov	r2, r0
   1eb08:      	add	r1, pc, lr
   1eb0c:      	bl	0xc740 <write@plt>      @ imm = #-0x123d4
   1eb10:      	mov	r0, r5
   1eb14:      	bl	0xc7d0 <strlen@plt>     @ imm = #-0x1234c
   1eb18:      	mov	r1, r5
   1eb1c:      	mov	r2, r0
   1eb20:      	mov	r0, #2
   1eb24:      	bl	0xc740 <write@plt>      @ imm = #-0x123ec
   1eb28:      	ldr	r3, [pc, #0x38]         @ 0x1eb68 <npe_abort+0x114>
   1eb2c:      	mov	r2, #5
   1eb30:      	mov	r0, #2
   1eb34:      	add	r1, pc, r3
   1eb38:      	bl	0xc740 <write@plt>      @ imm = #-0x12400
   1eb3c:      	bl	0xc500 <abort@plt>      @ imm = #-0x12644
   1eb40:      	add	r7, sp, #4
   1eb44:      	mov	r1, r6
   1eb48:      	mov	r0, r7
   1eb4c:      	bl	0x1e8ec <wlxs_log_error+0x10> @ imm = #-0x268
   1eb50:      	mov	r6, r0
   1eb54:      	b	0x1eaa4 <npe_abort+0x50> @ imm = #-0xb8
   1eb58:      	strdeq	r3, r4, [r0], -r0
   1eb5c:      	ldrdeq	r3, r4, [r0], -r12
   1eb60:      	strheq	r3, [r0], -r4
   1eb64:      	muleq	r0, r4, lr
   1eb68:      	andeq	r3, r0, r12, ror #28

0001eb6c <wcalloc_real>:
   1eb6c:      	push	{r3, r4, r5, lr}
   1eb70:      	mov	r5, r2
   1eb74:      	mov	r4, r3
   1eb78:      	bl	0xc62c <calloc@plt>     @ imm = #-0x12554
   1eb7c:      	cmp	r0, #0
   1eb80:      	popne	{r3, r4, r5, pc}
   1eb84:      	mov	r0, r5
   1eb88:      	mov	r1, r4
   1eb8c:      	bl	0x1e97c <oom_abort>     @ imm = #-0x218

0001eb90 <wmalloc_real>:
   1eb90:      	push	{r3, r4, r5, lr}
   1eb94:      	mov	r5, r1
   1eb98:      	mov	r4, r2
   1eb9c:      	bl	0xc8fc <malloc@plt>     @ imm = #-0x122a8
   1eba0:      	cmp	r0, #0
   1eba4:      	popne	{r3, r4, r5, pc}
   1eba8:      	mov	r0, r5
   1ebac:      	mov	r1, r4
   1ebb0:      	bl	0x1e97c <oom_abort>     @ imm = #-0x23c

0001ebb4 <wrealloc_real>:
   1ebb4:      	push	{r4, r5, r6, lr}
   1ebb8:      	mov	r4, r1
   1ebbc:      	mov	r6, r2
   1ebc0:      	mov	r5, r3
   1ebc4:      	bl	0xcaa0 <realloc@plt>    @ imm = #-0x1212c
   1ebc8:      	rsbs	r12, r0, #1
   1ebcc:      	movlo	r12, #0
   1ebd0:      	cmp	r4, #0
   1ebd4:      	moveq	r12, #0
   1ebd8:      	cmp	r12, #0
   1ebdc:      	popeq	{r4, r5, r6, pc}
   1ebe0:      	mov	r0, r6
   1ebe4:      	mov	r1, r5
   1ebe8:      	bl	0x1e97c <oom_abort>     @ imm = #-0x274
   1ebec:      	ldr	r3, [pc, #0x4]          @ 0x1ebf8 <wrealloc_real+0x44>
   1ebf0:      	ldr	r0, [pc, r3]
   1ebf4:      	bx	lr
   1ebf8:      	andeq	sp, r0, r0, asr r2
   1ebfc:      	str	lr, [sp, #-0x4]!
   1ec00:      	sub	sp, sp, #12
   1ec04:      	mov	r0, #1
   1ec08:      	mov	r1, sp
   1ec0c:      	bl	0xc53c <clock_gettime@plt> @ imm = #-0x126d8
   1ec10:      	cmp	r0, #0
   1ec14:      	bne	0x1ec30 <wrealloc_real+0x7c> @ imm = #0x14
   1ec18:      	ldr	r3, [pc, #0x30]         @ 0x1ec50 <wrealloc_real+0x9c>
   1ec1c:      	ldr	r2, [sp]
   1ec20:      	add	r0, pc, r3
   1ec24:      	str	r2, [r0]
   1ec28:      	add	sp, sp, #12
   1ec2c:      	ldr	pc, [sp], #4
   1ec30:      	ldr	r1, [pc, #0x1c]         @ 0x1ec54 <wrealloc_real+0xa0>
   1ec34:      	mov	r2, #34
   1ec38:      	ldr	r12, [pc, #0x18]        @ 0x1ec58 <wrealloc_real+0xa4>
   1ec3c:      	ldr	lr, [pc, #0x18]         @ 0x1ec5c <wrealloc_real+0xa8>
   1ec40:      	add	r0, pc, r1
   1ec44:      	add	r1, pc, r12
   1ec48:      	add	r3, pc, lr
   1ec4c:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x1258c
   1ec50:      	andeq	sp, r0, r0, lsr #4
   1ec54:      	andeq	r3, r0, r8, lsr #27
   1ec58:      	strheq	r3, [r0], -r0
   1ec5c:      	andeq	r3, r0, r0, ror #26

0001ec60 <wlxs_timeval_to_timestamp>:
   1ec60:      	cmp	r0, #0
   1ec64:      	push	{r4, lr}
   1ec68:      	beq	0x1eca4 <wlxs_timeval_to_timestamp+0x44> @ imm = #0x34
   1ec6c:      	ldr	r3, [r0, #0x4]
   1ec70:      	movw	r2, #0x4dd3
   1ec74:      	movt	r2, #0x1062
   1ec78:      	ldr	r1, [pc, #0x48]         @ 0x1ecc8 <wlxs_timeval_to_timestamp+0x68>
   1ec7c:      	ldr	r12, [r0]
   1ec80:      	mov	r0, #1000
   1ec84:      	smull	r4, r2, r2, r3
   1ec88:      	add	r1, pc, r1
   1ec8c:      	asr	r3, r3, #31
   1ec90:      	ldr	r4, [r1]
   1ec94:      	rsb	r1, r4, r12
   1ec98:      	rsb	r12, r3, r2, asr #6
   1ec9c:      	mla	r0, r0, r1, r12
   1eca0:      	pop	{r4, pc}
   1eca4:      	ldr	lr, [pc, #0x20]         @ 0x1eccc <wlxs_timeval_to_timestamp+0x6c>
   1eca8:      	mov	r2, #41
   1ecac:      	ldr	r0, [pc, #0x1c]         @ 0x1ecd0 <wlxs_timeval_to_timestamp+0x70>
   1ecb0:      	ldr	r1, [pc, #0x1c]         @ 0x1ecd4 <wlxs_timeval_to_timestamp+0x74>
   1ecb4:      	add	r4, pc, lr
   1ecb8:      	add	r0, pc, r0
   1ecbc:      	add	r3, r4, #20
   1ecc0:      	add	r1, pc, r1
   1ecc4:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x12604
   1ecc8:      	strheq	sp, [r0], -r8
   1eccc:      	strdeq	r3, r4, [r0], -r4
   1ecd0:      	andeq	r3, r0, r8, asr #26
   1ecd4:      	andeq	r3, r0, r4, lsr sp

0001ecd8 <wlxs_timestamp>:
   1ecd8:      	str	lr, [sp, #-0x4]!
   1ecdc:      	sub	sp, sp, #20
   1ece0:      	mov	r0, #1
   1ece4:      	mov	r1, sp
   1ece8:      	bl	0xc53c <clock_gettime@plt> @ imm = #-0x127b4
   1ecec:      	cmp	r0, #0
   1ecf0:      	bne	0x1ed28 <wlxs_timestamp+0x50> @ imm = #0x30
   1ecf4:      	ldr	r3, [sp, #0x4]
   1ecf8:      	movw	r2, #0x4dd3
   1ecfc:      	movt	r2, #0x1062
   1ed00:      	ldr	r1, [sp]
   1ed04:      	add	r0, sp, #8
   1ed08:      	smull	r12, lr, r2, r3
   1ed0c:      	asr	r12, r3, #31
   1ed10:      	str	r1, [sp, #0x8]
   1ed14:      	rsb	r3, r12, lr, asr #6
   1ed18:      	str	r3, [sp, #0xc]
   1ed1c:      	bl	0x1ec60 <wlxs_timeval_to_timestamp> @ imm = #-0xc4
   1ed20:      	add	sp, sp, #20
   1ed24:      	ldr	pc, [sp], #4
   1ed28:      	ldr	r0, [pc, #0x1c]         @ 0x1ed4c <wlxs_timestamp+0x74>
   1ed2c:      	mov	r2, #51
   1ed30:      	ldr	lr, [pc, #0x18]         @ 0x1ed50 <wlxs_timestamp+0x78>
   1ed34:      	ldr	r12, [pc, #0x18]        @ 0x1ed54 <wlxs_timestamp+0x7c>
   1ed38:      	add	r1, pc, r0
   1ed3c:      	add	r3, r1, #48
   1ed40:      	add	r0, pc, lr
   1ed44:      	add	r1, pc, r12
   1ed48:      	bl	0xc6c8 <__assert_fail@plt> @ imm = #-0x12688
   1ed4c:      	andeq	r3, r0, r0, ror r12
   1ed50:      	andeq	r3, r0, r8, lsr #25
   1ed54:      	strheq	r3, [r0], -r0
   1ed58:      	push	{r4, lr}
   1ed5c:      	mov	r4, r1
   1ed60:      	ldr	r1, [pc, #0x18]         @ 0x1ed80 <wlxs_timestamp+0xa8>
   1ed64:      	mov	r0, #2
   1ed68:      	add	r1, pc, r1
   1ed6c:      	bl	0x1e8a0 <wlxs_log>      @ imm = #-0x4d4
   1ed70:      	mov	r0, r4
   1ed74:      	bl	0xc920 <wl_display_terminate@plt> @ imm = #-0x1245c
   1ed78:      	mov	r0, #1
   1ed7c:      	pop	{r4, pc}
   1ed80:      	andeq	r3, r0, r12, lsr #25
   1ed84:      	subs	r2, r1, #1
   1ed88:      	bxeq	lr
   1ed8c:      	blo	0x1ef64 <wlxs_timestamp+0x28c> @ imm = #0x1d0
   1ed90:      	cmp	r0, r1
   1ed94:      	bls	0x1ef48 <wlxs_timestamp+0x270> @ imm = #0x1ac
   1ed98:      	tst	r1, r2
   1ed9c:      	beq	0x1ef54 <wlxs_timestamp+0x27c> @ imm = #0x1b0
   1eda0:      	clz	r3, r0
   1eda4:      	clz	r2, r1
   1eda8:      	sub	r3, r2, r3
   1edac:      	rsbs	r3, r3, #31
   1edb0:      	addne	r3, r3, r3, lsl #1
   1edb4:      	mov	r2, #0
   1edb8:      	addne	pc, pc, r3, lsl #2
   1edbc:      	nop
   1edc0:      	cmp	r0, r1, lsl #31
   1edc4:      	adc	r2, r2, r2
   1edc8:      	subhs	r0, r0, r1, lsl #31
   1edcc:      	cmp	r0, r1, lsl #30
   1edd0:      	adc	r2, r2, r2
   1edd4:      	subhs	r0, r0, r1, lsl #30
   1edd8:      	cmp	r0, r1, lsl #29
   1eddc:      	adc	r2, r2, r2
   1ede0:      	subhs	r0, r0, r1, lsl #29
   1ede4:      	cmp	r0, r1, lsl #28
   1ede8:      	adc	r2, r2, r2
   1edec:      	subhs	r0, r0, r1, lsl #28
   1edf0:      	cmp	r0, r1, lsl #27
   1edf4:      	adc	r2, r2, r2
   1edf8:      	subhs	r0, r0, r1, lsl #27
   1edfc:      	cmp	r0, r1, lsl #26
   1ee00:      	adc	r2, r2, r2
   1ee04:      	subhs	r0, r0, r1, lsl #26
   1ee08:      	cmp	r0, r1, lsl #25
   1ee0c:      	adc	r2, r2, r2
   1ee10:      	subhs	r0, r0, r1, lsl #25
   1ee14:      	cmp	r0, r1, lsl #24
   1ee18:      	adc	r2, r2, r2
   1ee1c:      	subhs	r0, r0, r1, lsl #24
   1ee20:      	cmp	r0, r1, lsl #23
   1ee24:      	adc	r2, r2, r2
   1ee28:      	subhs	r0, r0, r1, lsl #23
   1ee2c:      	cmp	r0, r1, lsl #22
   1ee30:      	adc	r2, r2, r2
   1ee34:      	subhs	r0, r0, r1, lsl #22
   1ee38:      	cmp	r0, r1, lsl #21
   1ee3c:      	adc	r2, r2, r2
   1ee40:      	subhs	r0, r0, r1, lsl #21
   1ee44:      	cmp	r0, r1, lsl #20
   1ee48:      	adc	r2, r2, r2
   1ee4c:      	subhs	r0, r0, r1, lsl #20
   1ee50:      	cmp	r0, r1, lsl #19
   1ee54:      	adc	r2, r2, r2
   1ee58:      	subhs	r0, r0, r1, lsl #19
   1ee5c:      	cmp	r0, r1, lsl #18
   1ee60:      	adc	r2, r2, r2
   1ee64:      	subhs	r0, r0, r1, lsl #18
   1ee68:      	cmp	r0, r1, lsl #17
   1ee6c:      	adc	r2, r2, r2
   1ee70:      	subhs	r0, r0, r1, lsl #17
   1ee74:      	cmp	r0, r1, lsl #16
   1ee78:      	adc	r2, r2, r2
   1ee7c:      	subhs	r0, r0, r1, lsl #16
   1ee80:      	cmp	r0, r1, lsl #15
   1ee84:      	adc	r2, r2, r2
   1ee88:      	subhs	r0, r0, r1, lsl #15
   1ee8c:      	cmp	r0, r1, lsl #14
   1ee90:      	adc	r2, r2, r2
   1ee94:      	subhs	r0, r0, r1, lsl #14
   1ee98:      	cmp	r0, r1, lsl #13
   1ee9c:      	adc	r2, r2, r2
   1eea0:      	subhs	r0, r0, r1, lsl #13
   1eea4:      	cmp	r0, r1, lsl #12
   1eea8:      	adc	r2, r2, r2
   1eeac:      	subhs	r0, r0, r1, lsl #12
   1eeb0:      	cmp	r0, r1, lsl #11
   1eeb4:      	adc	r2, r2, r2
   1eeb8:      	subhs	r0, r0, r1, lsl #11
   1eebc:      	cmp	r0, r1, lsl #10
   1eec0:      	adc	r2, r2, r2
   1eec4:      	subhs	r0, r0, r1, lsl #10
   1eec8:      	cmp	r0, r1, lsl #9
   1eecc:      	adc	r2, r2, r2
   1eed0:      	subhs	r0, r0, r1, lsl #9
   1eed4:      	cmp	r0, r1, lsl #8
   1eed8:      	adc	r2, r2, r2
   1eedc:      	subhs	r0, r0, r1, lsl #8
   1eee0:      	cmp	r0, r1, lsl #7
   1eee4:      	adc	r2, r2, r2
   1eee8:      	subhs	r0, r0, r1, lsl #7
   1eeec:      	cmp	r0, r1, lsl #6
   1eef0:      	adc	r2, r2, r2
   1eef4:      	subhs	r0, r0, r1, lsl #6
   1eef8:      	cmp	r0, r1, lsl #5
   1eefc:      	adc	r2, r2, r2
   1ef00:      	subhs	r0, r0, r1, lsl #5
   1ef04:      	cmp	r0, r1, lsl #4
   1ef08:      	adc	r2, r2, r2
   1ef0c:      	subhs	r0, r0, r1, lsl #4
   1ef10:      	cmp	r0, r1, lsl #3
   1ef14:      	adc	r2, r2, r2
   1ef18:      	subhs	r0, r0, r1, lsl #3
   1ef1c:      	cmp	r0, r1, lsl #2
   1ef20:      	adc	r2, r2, r2
   1ef24:      	subhs	r0, r0, r1, lsl #2
   1ef28:      	cmp	r0, r1, lsl #1
   1ef2c:      	adc	r2, r2, r2
   1ef30:      	subhs	r0, r0, r1, lsl #1
   1ef34:      	cmp	r0, r1
   1ef38:      	adc	r2, r2, r2
   1ef3c:      	subhs	r0, r0, r1
   1ef40:      	mov	r0, r2
   1ef44:      	bx	lr
   1ef48:      	moveq	r0, #1
   1ef4c:      	movne	r0, #0
   1ef50:      	bx	lr
   1ef54:      	clz	r2, r1
   1ef58:      	rsb	r2, r2, #31
   1ef5c:      	lsr	r0, r0, r2
   1ef60:      	bx	lr
   1ef64:      	cmp	r0, #0
   1ef68:      	mvnne	r0, #0
   1ef6c:      	b	0x1ef90 <wlxs_timestamp+0x2b8> @ imm = #0x1c
   1ef70:      	cmp	r1, #0
   1ef74:      	beq	0x1ef64 <wlxs_timestamp+0x28c> @ imm = #-0x18
   1ef78:      	push	{r0, r1, lr}
   1ef7c:      	bl	0x1ed84 <wlxs_timestamp+0xac> @ imm = #-0x200
   1ef80:      	pop	{r1, r2, lr}
   1ef84:      	mul	r3, r2, r0
   1ef88:      	sub	r1, r1, r3
   1ef8c:      	bx	lr
   1ef90:      	push	{r1, lr}
   1ef94:      	mov	r0, #8
   1ef98:      	bl	0xc890 <raise@plt>      @ imm = #-0x12710
   1ef9c:      	pop	{r1, pc}

0001efa0 <__libc_csu_init>:
   1efa0:      	push	{r3, r4, r5, r6, r7, r8, r9, lr}
   1efa4:      	mov	r7, r0
   1efa8:      	ldr	r6, [pc, #0x4c]         @ 0x1effc <__libc_csu_init+0x5c>
   1efac:      	mov	r8, r1
   1efb0:      	ldr	r5, [pc, #0x48]         @ 0x1f000 <__libc_csu_init+0x60>
   1efb4:      	mov	r9, r2
   1efb8:      	bl	0xc48c <_init>          @ imm = #-0x12b34
   1efbc:      	add	r0, pc, r6
   1efc0:      	add	r5, pc, r5
   1efc4:      	rsb	r1, r5, r0
   1efc8:      	asrs	r6, r1, #2
   1efcc:      	popeq	{r3, r4, r5, r6, r7, r8, r9, pc}
   1efd0:      	sub	r5, r5, #4
   1efd4:      	mov	r4, #0
   1efd8:      	add	r4, r4, #1
   1efdc:      	ldr	r3, [r5, #0x4]!
   1efe0:      	mov	r0, r7
   1efe4:      	mov	r1, r8
   1efe8:      	mov	r2, r9
   1efec:      	blx	r3
   1eff0:      	cmp	r4, r6
   1eff4:      	bne	0x1efd8 <__libc_csu_init+0x38> @ imm = #-0x24
   1eff8:      	pop	{r3, r4, r5, r6, r7, r8, r9, pc}
   1effc:      	andeq	r12, r0, r8, asr #17
   1f000:      	andeq	r12, r0, r0, asr #17

0001f004 <__libc_csu_fini>:
   1f004:      	bx	lr

Disassembly of section .fini:

0001f008 <_fini>:
   1f008:      	push	{r3, lr}
   1f00c:      	pop	{r3, pc}
