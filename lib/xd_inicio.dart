import 'package:flutter/material.dart';
import 'package:adobe_xd/pinned.dart';
import './xd_login.dart';
import 'package:adobe_xd/page_link.dart';
import './xd_perfil.dart';

class XDInicio extends StatelessWidget {
  XDInicio({
    required Key key,
  }) : super(key: key);
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: const Color(0xffffffff),
      body: Stack(
        children: <Widget>[
          Pinned.fromPins(
            Pin(start: 38.0, end: 38.0),
            Pin(size: 50.0, middle: 0.8348),
            child: PageLink(
              links: [
                PageLinkInfo(
                  transition: LinkTransition.Fade,
                  ease: Curves.easeOut,
                  duration: 0.3,
                  pageBuilder: () => XDLogin(key: const Key("login")),
                ),
              ],
              child: Container(
                decoration: BoxDecoration(
                  color: const Color(0xff2d3f69),
                  borderRadius: BorderRadius.circular(17.0),
                ),
              ),
            ),
          ),
          Pinned.fromPins(
            Pin(start: 38.0, end: 38.0),
            Pin(size: 50.0, middle: 0.4855),
            child: Container(
              decoration: BoxDecoration(
                color: const Color(0xff2d3f69),
                borderRadius: BorderRadius.circular(17.0),
              ),
            ),
          ),
          Pinned.fromPins(
            Pin(start: 38.0, end: 38.0),
            Pin(size: 50.0, middle: 0.401),
            child: PageLink(
              links: [
                PageLinkInfo(
                  transition: LinkTransition.Fade,
                  ease: Curves.easeOut,
                  duration: 0.3,
                  pageBuilder: () => XDPerfil(key: const Key("perfil")),
                ),
              ],
              child: Container(
                decoration: BoxDecoration(
                  color: const Color(0xff2d3f69),
                  borderRadius: BorderRadius.circular(17.0),
                ),
              ),
            ),
          ),
          Pinned.fromPins(
            Pin(size: 46.0, middle: 0.5),
            Pin(size: 21.0, end: 145.0),
            child: Text(
              'Volver',
              style: TextStyle(
                fontFamily: 'Poppins',
                fontSize: 15,
                color: const Color(0xffededed),
                fontWeight: FontWeight.w300,
              ),
              softWrap: false,
            ),
          ),
          Align(
            alignment: Alignment(0.0, -0.027),
            child: SizedBox(
              width: 108.0,
              height: 21.0,
              child: Text(
                'Añadir usuario',
                style: TextStyle(
                  fontFamily: 'Poppins',
                  fontSize: 15,
                  color: const Color(0xffededed),
                  fontWeight: FontWeight.w300,
                ),
                softWrap: false,
              ),
            ),
          ),
          Align(
            alignment: Alignment(0.003, -0.19),
            child: SizedBox(
              width: 65.0,
              height: 21.0,
              child: Text(
                'Ver perfil',
                style: TextStyle(
                  fontFamily: 'Poppins',
                  fontSize: 15,
                  color: const Color(0xffededed),
                  fontWeight: FontWeight.w300,
                ),
                softWrap: false,
              ),
            ),
          ),
        ],
      ),
    );
  }
}
