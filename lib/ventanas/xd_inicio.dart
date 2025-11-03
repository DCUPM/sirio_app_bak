import 'package:flutter/material.dart';
import 'package:adobe_xd/pinned.dart';
import 'package:prueba_adobe/ventanas/tareas.dart';
import 'package:prueba_adobe/ventanas/tareas/completartareas.dart';
import 'package:prueba_adobe/ventanas/tareas/objetivos/gestionobjetivos.dart';
import 'package:prueba_adobe/ventanas/usuarios/crearusuario.dart';
import 'package:prueba_adobe/ventanas/tareas/gestiontareas.dart';
import 'xd_login.dart';
import 'package:adobe_xd/page_link.dart';
import 'usuarios/perfil.dart';
import 'xd_vertareas.dart';
import 'tareas/creartipotarea.dart';
import 'package:prueba_adobe/ventanas/tareas/objetivos/crearobjetivos.dart';
import 'usuarios/gestionusuarios.dart';
import 'tareas/objetivos/gestionobjetivos.dart';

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
            Pin(size: 50.0, middle: 0.28),
            child: Stack(
              children: <Widget>[
                PageLink(
                  links: [
                    PageLinkInfo(
                      transition: LinkTransition.Fade,
                      ease: Curves.easeOut,
                      duration: 0.3,
                      pageBuilder: () => CrearUsuario(),
                    )],
                  child: Container(
                    decoration: BoxDecoration(
                      color: const Color(0xff2d3f69),
                      borderRadius: BorderRadius.circular(17.0),
                    ),
                  ),
                ),
                const Align(
                  alignment: Alignment(0.0, 0.034),
                  child: SizedBox(
                    width: double.infinity,
                    height: double.infinity,
                    child: Center(
                      child: Text(
                        'Añadir usuario',
                        style: TextStyle(
                          fontFamily: 'Poppins',
                          fontSize: 15,
                          color: Color(0xffededed),
                          fontWeight: FontWeight.w300,
                        ),
                        softWrap: false,
                      ),
                    ),
                  ),
                ),
              ],
            ),
          ),
          Pinned.fromPins(
            Pin(start: 38.0, end: 38.0),
            Pin(size: 50.0, middle: 0.36),
            child: Stack(
              children: <Widget>[
                PageLink(
                  links: [
                    PageLinkInfo(
                      transition: LinkTransition.Fade,
                      ease: Curves.easeOut,
                      duration: 0.3,
                      pageBuilder: () => GestionUsuarios(),
                    ),
                  ],
                  child: Container(
                    decoration: BoxDecoration(
                      color: const Color(0xff2d3f69),
                      borderRadius: BorderRadius.circular(17.0),
                    ),
                  ),
                ),
                Align(
                  alignment: Alignment(0.0, 0.034),
                  child: SizedBox(
                    width: double.infinity,
                    height: double.infinity,
                    child: Center(
                      child: Text(
                        'Gestión de Usuarios',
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
                ),
              ],
            ),
          ),
          Pinned.fromPins(
            Pin(start: 38.0, end: 38.0),
            Pin(size: 50.0, middle: 0.2),
            child: Stack(
              children: <Widget>[
                PageLink(
                  links: [
                    PageLinkInfo(
                      transition: LinkTransition.Fade,
                      ease: Curves.easeOut,
                      duration: 0.3,
                      pageBuilder: () => ProfileScreen(),
                    ),
                  ],
                  child: Container(
                    decoration: BoxDecoration(
                      color: const Color(0xff2d3f69),
                      borderRadius: BorderRadius.circular(17.0),
                    ),
                  ),
                ),
                Align(
                  alignment: Alignment(0.004, 0.034),
                  child: SizedBox(
                    width: double.infinity,
                    height: double.infinity,
                    child: Center(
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
                ),
              ],
            ),
          ),
          Pinned.fromPins(
            Pin(start: 38.0, end: 38.0),
            Pin(size: 50.0, middle: 0.44),
            child: Stack(
              children: <Widget>[
                PageLink(
                  links: [
                    PageLinkInfo(
                      transition: LinkTransition.Fade,
                      ease: Curves.easeOut,
                      duration: 0.3,
                      pageBuilder: () => TareasScreen(),
                    ),
                  ],
                  child: Container(
                    decoration: BoxDecoration(
                      color: const Color(0xff2d3f69),
                      borderRadius: BorderRadius.circular(17.0),
                    ),
                  ),
                ),
                Align(
                  alignment: Alignment(0.0, 0.034),
                  child: SizedBox(
                    width: double.infinity,
                    height: double.infinity,
                    child: Center(
                      child: Text(
                        'Tareas',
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
                ),
              ],
            ),
          ),
          Pinned.fromPins(
            Pin(start: 38.0, end: 38.0),
            Pin(size: 50.0, middle: 0.52),
            child: Stack(
              children: <Widget>[
                PageLink(
                  links: [
                    PageLinkInfo(
                      transition: LinkTransition.Fade,
                      ease: Curves.easeOut,
                      duration: 0.3,
                      pageBuilder: () => CrearTipoTarea(),
                    ),
                  ],
                  child: Container(
                    decoration: BoxDecoration(
                      color: const Color(0xff2d3f69),
                      borderRadius: BorderRadius.circular(17.0),
                    ),
                  ),
                ),
                Align(
                  alignment: Alignment(0.0, 0.034),
                  child: SizedBox(
                    width: double.infinity,
                    height: double.infinity,
                    child: Center(
                      child: Text(
                        'Crear Tarea',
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
                ),
              ],
            ),
          ),

          Pinned.fromPins(
            Pin(start: 38.0, end: 38.0),
            Pin(size: 50.0, middle: 0.6),
            child: Stack(
              children: <Widget>[
                PageLink(
                  links: [
                    PageLinkInfo(
                      transition: LinkTransition.Fade,
                      ease: Curves.easeOut,
                      duration: 0.3,
                      pageBuilder: () => GestionTareas(),
                    ),
                  ],
                  child: Container(
                    decoration: BoxDecoration(
                      color: const Color(0xff2d3f69),
                      borderRadius: BorderRadius.circular(17.0),
                    ),
                  ),
                ),
                Align(
                  alignment: Alignment(0.0, 0.034),
                  child: SizedBox(
                    width: double.infinity,
                    height: double.infinity,
                    child: Center(
                      child: Text(
                        'Gestión de Tareas',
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
                ),
              ],
            ),
          ),
          Pinned.fromPins(
            Pin(start: 38.0, end: 38.0),
            Pin(size: 50.0, middle: 0.68),
            child: Stack(
              children: <Widget>[
                PageLink(
                  links: [
                    PageLinkInfo(
                      transition: LinkTransition.Fade,
                      ease: Curves.easeOut,
                      duration: 0.3,
                      pageBuilder: () => CrearObjetivos(),
                    ),
                  ],
                  child: Container(
                    decoration: BoxDecoration(
                      color: const Color(0xff2d3f69),
                      borderRadius: BorderRadius.circular(17.0),
                    ),
                  ),
                ),
                const Align(
                  alignment: Alignment(0.0, 0.034),
                  child: SizedBox(
                    width: double.infinity,
                    height: double.infinity,
                    child: Center(
                      child: Text(
                        'Crear Objetivo',
                        style: TextStyle(
                          fontFamily: 'Poppins',
                          fontSize: 15,
                          color: Color(0xffededed),
                          fontWeight: FontWeight.w300,
                        ),
                        softWrap: false,
                      ),
                    ),
                  ),
                ),
              ],
            ),
          ),
          Pinned.fromPins(
            Pin(start: 38.0, end: 38.0),
            Pin(size: 50.0, middle: 0.76),
            child: Stack(
              children: <Widget>[
                PageLink(
                  links: [
                    PageLinkInfo(
                      transition: LinkTransition.Fade,
                      ease: Curves.easeOut,
                      duration: 0.3,
                      pageBuilder: () => GestionObjetivos(),
                    ),
                  ],
                  child: Container(
                    decoration: BoxDecoration(
                      color: const Color(0xff2d3f69),
                      borderRadius: BorderRadius.circular(17.0),
                    ),
                  ),
                ),
                Align(
                  alignment: Alignment(0.0, 0.034),
                  child: SizedBox(
                    width: double.infinity,
                    height: double.infinity,
                    child: Center(
                      child: Text(
                        'Gestión de Objetivos',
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
                ),
              ],
            ),
          ),
          Pinned.fromPins(
            Pin(start: 38.0, end: 38.0),
            Pin(size: 50.0, middle: 0.84),
            child: Stack(
              children: <Widget>[
                PageLink(
                  links: [
                    PageLinkInfo(
                      transition: LinkTransition.Fade,
                      ease: Curves.easeOut,
                      duration: 0.3,
                      pageBuilder: () => CompletarTareasScreen(),
                    ),
                  ],
                  child: Container(
                    decoration: BoxDecoration(
                      color: const Color(0xff2d3f69),
                      borderRadius: BorderRadius.circular(17.0),
                    ),
                  ),
                ),
                Align(
                  alignment: Alignment(0.0, 0.034),
                  child: SizedBox(
                    width: double.infinity,
                    height: double.infinity,
                    child: Center(
                      child: Text(
                        'Completar tareas',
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
                ),
              ],
            ),
          ),
          Pinned.fromPins(
            Pin(start: 38.0, end: 38.0),
            Pin(size: 50.0, middle: 0.92),
            child: Stack(
              children: <Widget>[
                PageLink(
                  links: [
                    PageLinkInfo(
                      transition: LinkTransition.Fade,
                      ease: Curves.easeOut,
                      duration: 0.3,
                      pageBuilder: () => LoginScreen(),
                    ),
                  ],
                  child: Container(
                    decoration: BoxDecoration(
                      color: const Color(0xff2d3f69),
                      borderRadius: BorderRadius.circular(17.0),
                    ),
                  ),
                ),
                Align(
                  alignment: Alignment(0.0, 0.034),
                  child: SizedBox(
                    width: double.infinity,
                    height: double.infinity,
                    child: Center(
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
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}