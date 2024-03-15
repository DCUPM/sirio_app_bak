import 'package:flutter/material.dart';
import 'package:adobe_xd/pinned.dart';
import './xd_inicio.dart';
import 'package:adobe_xd/page_link.dart';
import 'package:flutter_svg/flutter_svg.dart';

class XDLogin extends StatelessWidget {
  XDLogin({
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
            Pin(size: 50.0, middle: 0.6318),
            child: Container(
              decoration: BoxDecoration(
                color: const Color(0xfff5f5f5),
                borderRadius: BorderRadius.circular(17.0),
              ),
            ),
          ),
          Pinned.fromPins(
            Pin(start: 38.0, end: 38.0),
            Pin(size: 50.0, middle: 0.715),
            child: Container(
              decoration: BoxDecoration(
                color: const Color(0xfff5f5f5),
                borderRadius: BorderRadius.circular(17.0),
              ),
            ),
          ),
          Pinned.fromPins(
            Pin(start: 38.0, end: 38.0),
            Pin(size: 50.0, middle: 0.8298),
            child: PageLink(
              links: [
                PageLinkInfo(
                  transition: LinkTransition.Fade,
                  ease: Curves.easeOut,
                  duration: 0.3,
                  pageBuilder: () => XDInicio(key: const Key("login")),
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
            Pin(size: 56.0, start: 58.0),
            Pin(size: 21.0, middle: 0.629),
            child: Text(
              'Usuario',
              style: TextStyle(
                fontFamily: 'Poppins',
                fontSize: 15,
                color: const Color(0xff707070),
                fontWeight: FontWeight.w300,
              ),
              softWrap: false,
            ),
          ),
          Pinned.fromPins(
            Pin(size: 119.0, start: 44.0),
            Pin(size: 25.0, middle: 0.5636),
            child: Text(
              'Iniciar sesión',
              style: TextStyle(
                fontFamily: 'Poppins',
                fontSize: 18,
                color: const Color(0xff2d3f69),
                fontWeight: FontWeight.w500,
              ),
              softWrap: false,
            ),
          ),
          Pinned.fromPins(
            Pin(size: 88.0, start: 58.0),
            Pin(size: 21.0, middle: 0.708),
            child: Text(
              'Contraseña',
              style: TextStyle(
                fontFamily: 'Poppins',
                fontSize: 15,
                color: const Color(0xff707070),
                fontWeight: FontWeight.w300,
              ),
              softWrap: false,
            ),
          ),
          Align(
            alignment: Alignment(-0.038, 0.637),
            child: SizedBox(
              width: 43.0,
              height: 21.0,
              child: Text(
                'Entrar',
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
          Pinned.fromPins(
            Pin(size: 13.9, end: 56.2),
            Pin(size: 15.0, middle: 0.6256),
            child: SvgPicture.string(
              _svg_qqyz5h,
              allowDrawingOutsideViewBox: true,
              fit: BoxFit.fill,
            ),
          ),
          Pinned.fromPins(
            Pin(start: 37.0, end: 36.0),
            Pin(size: 205.0, middle: 0.2868),
            child:
                // Adobe XD layer: 'logo' (shape)
                Container(
              decoration: BoxDecoration(
                image: DecorationImage(
                  image: const AssetImage('assets/images/logo.png'),
                  fit: BoxFit.fill,
                ),
              ),
            ),
          ),
          Pinned.fromPins(
            Pin(size: 12.9, end: 56.2),
            Pin(size: 15.0, middle: 0.7059),
            child: Stack(
              children: <Widget>[
                Pinned.fromPins(
                  Pin(start: 0.0, end: 0.0),
                  Pin(size: 9.4, end: 0.0),
                  child: Container(
                    decoration: BoxDecoration(
                      borderRadius: BorderRadius.circular(1.0),
                      border: Border.all(
                          width: 1.0, color: const Color(0xff7f7f7f)),
                    ),
                  ),
                ),
                Pinned.fromPins(
                  Pin(size: 4.8, middle: 0.5),
                  Pin(size: 4.8, start: 1.6),
                  child: Container(
                    decoration: BoxDecoration(
                      borderRadius: BorderRadius.circular(1.0),
                      border: Border.all(
                          width: 1.0, color: const Color(0xff7f7f7f)),
                    ),
                  ),
                ),
                Pinned.fromPins(
                  Pin(start: 2.5, end: 2.5),
                  Pin(size: 6.4, start: 0.0),
                  child: Container(
                    decoration: BoxDecoration(
                      borderRadius: BorderRadius.circular(1.0),
                      border: Border.all(
                          width: 1.0, color: const Color(0xff7f7f7f)),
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

const String _svg_qqyz5h =
    '<svg viewBox="317.9 518.0 13.9 15.0" ><path transform="translate(-3.65, -9.5)" d="M 334.9307556152344 541.554443359375 L 335.4142761230469 541.6737060546875 C 335.4232177734375 541.6346435546875 335.4281921386719 541.594482421875 335.4281921386719 541.554443359375 L 334.9307556152344 541.554443359375 Z M 334.4064636230469 541.5313110351562 L 322.4630126953125 541.5313110351562 L 322.4630126953125 542.5335693359375 L 334.4064636230469 542.5335693359375 L 334.4064636230469 541.5313110351562 Z M 322.4630126953125 541.5313110351562 C 322.4590454101562 541.5313110351562 322.4640197753906 541.5303344726562 322.4729614257812 541.5343017578125 C 322.4809265136719 541.5384521484375 322.4869079589844 541.54345703125 322.4908752441406 541.5474243164062 L 322.4938659667969 541.5524291992188 L 322.494873046875 541.5534057617188 L 322.494873046875 541.554443359375 L 321.5 541.554443359375 C 321.5 542.0194702148438 321.8492126464844 542.5335693359375 322.4630126953125 542.5335693359375 L 322.4630126953125 541.5313110351562 Z M 322.494873046875 540.4188842773438 L 321.5 540.4188842773438 L 321.5 541.554443359375 L 322.494873046875 541.554443359375 L 322.494873046875 540.4188842773438 Z M 322.494873046875 540.4188842773438 C 322.494873046875 537.638671875 324.6696472167969 535.4216918945312 327.3568115234375 535.4216918945312 L 327.3568115234375 534.4194946289062 C 324.1025695800781 534.4194946289062 321.5 537.1024169921875 321.5 540.4188842773438 L 322.494873046875 540.4188842773438 Z M 327.3568115234375 535.4216918945312 L 329.5713806152344 535.4216918945312 L 329.5713806152344 534.4194946289062 L 327.3568115234375 534.4194946289062 L 327.3568115234375 535.4216918945312 Z M 329.5713806152344 535.4216918945312 C 332.258544921875 535.4216918945312 334.4333190917969 537.638671875 334.4333190917969 540.4188842773438 L 335.4281921386719 540.4188842773438 C 335.4281921386719 537.1024169921875 332.8256225585938 534.4194946289062 329.5713806152344 534.4194946289062 L 329.5713806152344 535.4216918945312 Z M 334.4333190917969 541.554443359375 L 335.4281921386719 541.554443359375 L 335.4281921386719 540.4188842773438 L 334.4333190917969 540.4188842773438 L 334.4333190917969 541.554443359375 Z M 334.447265625 541.4351196289062 C 334.4462585449219 541.4391479492188 334.4422912597656 541.4522094726562 334.4313354492188 541.47021484375 C 334.42138671875 541.4882202148438 334.407470703125 541.5042724609375 334.3935241699219 541.518310546875 C 334.3796081542969 541.5313110351562 334.3696594238281 541.5363159179688 334.3676452636719 541.5372924804688 C 334.36669921875 541.5384521484375 334.3796081542969 541.5313110351562 334.4064636230469 541.5313110351562 L 334.4064636230469 542.5335693359375 C 334.6889953613281 542.5335693359375 334.9218139648438 542.393310546875 335.0750122070312 542.2479858398438 C 335.2312316894531 542.099609375 335.3595581054688 541.898193359375 335.4142761230469 541.6737060546875 L 334.447265625 541.4351196289062 Z M 328.4053955078125 534.9566650390625 C 330.4269714355469 534.9566650390625 332.0496215820312 533.2789306640625 332.0496215820312 531.2283325195312 L 331.0547485351562 531.2283325195312 C 331.0547485351562 532.7427368164062 329.8599243164062 533.9544067382812 328.4053955078125 533.9544067382812 L 328.4053955078125 534.9566650390625 Z M 332.0496215820312 531.2283325195312 C 332.0496215820312 529.1777954101562 330.4269714355469 527.5000610351562 328.4053955078125 527.5000610351562 L 328.4053955078125 528.5022583007812 C 329.8599243164062 528.5022583007812 331.0547485351562 529.7139282226562 331.0547485351562 531.2283325195312 L 332.0496215820312 531.2283325195312 Z M 328.4053955078125 527.5000610351562 C 326.3848266601562 527.5000610351562 324.7621765136719 529.1777954101562 324.7621765136719 531.2283325195312 L 325.7570495605469 531.2283325195312 C 325.7570495605469 529.7139282226562 326.951904296875 528.5022583007812 328.4053955078125 528.5022583007812 L 328.4053955078125 527.5000610351562 Z M 324.7621765136719 531.2283325195312 C 324.7621765136719 533.2789306640625 326.3848266601562 534.9566650390625 328.4053955078125 534.9566650390625 L 328.4053955078125 533.9544067382812 C 326.951904296875 533.9544067382812 325.7570495605469 532.7427368164062 325.7570495605469 531.2283325195312 L 324.7621765136719 531.2283325195312 Z" fill="#7f7f7f" stroke="none" stroke-width="1" stroke-miterlimit="4" stroke-linecap="butt" /></svg>';
